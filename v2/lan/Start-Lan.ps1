param(
    [string] $Address,
    [ValidateRange(1, 65535)] [int] $Port = 8443,
    [string] $SiteName,
    [string] $State,
    [switch] $IpOnly,
    [string] $Invite,
    [switch] $ChoosePassword,
    [switch] $StopServer
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$python = Join-Path $repo '.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) {
    throw "Create this checkout's venv with 'py -3 -m venv .venv', then install cryptography and zeroconf==0.154.1 in it."
}
Push-Location $repo
try {
    $stateArgs = @()
    if ($State) { $stateArgs += @('--state', $State) }
    if ($Invite) {
        $inviteOptions = if ($ChoosePassword) { @('--choose-password') } else { @() }
        & $python -m v2.lan.host @stateArgs invite $Invite @inviteOptions
    } else {
        $action = if ($StopServer) { 'stop' } else { 'serve' }
        $options = @('--port', $Port)
        if ($SiteName -and $IpOnly) { throw "Use -SiteName or -IpOnly." }
        if (!$IpOnly) {
            if (!$SiteName) {
                $SiteName = & $python -m v2.lan.discovery
                if ($LASTEXITCODE -ne 0) { throw "Could not determine this computer's local name." }
            }
            $options += @('--site-name', $SiteName)
        }
        if (!$Address -and (!$StopServer -or $IpOnly)) {
            $privateV4 = '^(10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.)'
            $candidates = @(foreach ($adapter in [Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces()) {
                if ($adapter.OperationalStatus -ne 'Up') { continue }
                $properties = $adapter.GetIPProperties()
                if (!($properties.GatewayAddresses | Where-Object { $_.Address.AddressFamily -eq 'InterNetwork' })) { continue }
                foreach ($unicast in $properties.UnicastAddresses) {
                    $ip = $unicast.Address
                    if ($ip.AddressFamily -eq 'InterNetwork' -and $ip.IPAddressToString -match $privateV4) {
                        [pscustomobject]@{
                            Address = $ip.IPAddressToString
                            Index = $properties.GetIPv4Properties().Index
                            Wifi = $adapter.NetworkInterfaceType -eq 'Wireless80211'
                        }
                    }
                }
            })
            $wireless = @($candidates | Where-Object Wifi)
            if ($wireless.Count) { $candidates = $wireless }
            if ($candidates.Count -ne 1) { throw "Supply -Address with the Wi-Fi or hotspot IPv4 address." }
            $Address = $candidates[0].Address
            if (!$StopServer -and !$IpOnly) { $options += @('--interface', $candidates[0].Index) }
        }
        if ($Address) { $options += @('--host', $Address) }
        & $python -m v2.lan.host @stateArgs $action @options
    }
    if ($LASTEXITCODE -ne 0) { throw "LAN host exited with code $LASTEXITCODE" }
} finally {
    Pop-Location
}
