param(
    [string] $Address,
    [ValidateRange(1, 65535)] [int] $Port = 8443,
    [string] $Invite,
    [switch] $ChoosePassword,
    [switch] $StopServer
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$python = Join-Path $repo '.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) {
    throw "Create this checkout's venv with 'py -3 -m venv .venv', then install cryptography in it."
}
Push-Location $repo
try {
    if ($Invite) {
        $inviteOptions = if ($ChoosePassword) { @('--choose-password') } else { @() }
        & $python -m v2.lan.host invite $Invite @inviteOptions
    } else {
        if (!$Address) {
            $candidates = @(Get-NetIPConfiguration | Where-Object {
                $_.IPv4DefaultGateway -and $_.NetAdapter.Status -eq 'Up'
            } | ForEach-Object { $_.IPv4Address.IPAddress })
            if ($candidates.Count -ne 1) { throw "Supply -Address with the Wi-Fi or hotspot IPv4 address." }
            $Address = $candidates[0]
        }
        $action = if ($StopServer) { 'stop' } else { 'serve' }
        & $python -m v2.lan.host $action --host $Address --port $Port
    }
    if ($LASTEXITCODE -ne 0) { throw "LAN host exited with code $LASTEXITCODE" }
} finally {
    Pop-Location
}
