<# Extract into a fresh, non-installed directory and check the files distributed by Windows Installer. #>
[CmdletBinding()]
param([switch]$Connected)
$ErrorActionPreference = "Stop"
$root = (Get-Item -LiteralPath $PSScriptRoot).Parent.FullName
$msi = (Get-Item -LiteralPath (Join-Path $root "dist\ECNUchat-Windows-x64.msi")).FullName
$testDir = Join-Path $root ("build\msi-test-" + [guid]::NewGuid().ToString("N").Substring(0,8))
$null = New-Item -ItemType Directory -Path $testDir
$log = Join-Path $testDir "extract.log"
$target = Join-Path $testDir "payload"
$argList = @('/a', ('"' + $msi + '"'), '/qn', ('TARGETDIR="' + $target + '"'), '/L*v', ('"' + $log + '"'))
$job = Start-Process -FilePath "$env:SystemRoot\System32\msiexec.exe" -ArgumentList $argList -Wait -PassThru -WindowStyle Hidden
if ($job.ExitCode -ne 0) {
    throw "MSI /a failed ($($job.ExitCode)). See $log"
}
$exe = @(Get-ChildItem -LiteralPath $target -Recurse -File -Filter ECNUchat.exe)
if ($exe.Count -ne 1) { throw "Expected exactly one ECNUchat.exe" }
$dir = $exe[0].Directory.FullName
$original = (Get-Item -LiteralPath (Join-Path $root 'build\frozen\ECNUchat')).FullName
$files = @(Get-ChildItem -LiteralPath $original -Recurse -File)
foreach ($file in $files) {
    $path = Join-Path $dir ($file.FullName.Substring($original.Length + 1))
    if ((Get-FileHash -LiteralPath $path).Hash -ne (Get-FileHash -LiteralPath $file.FullName).Hash) {
        throw "Installer file mismatch: $path"
    }
}
Write-Output "Verified $($files.Count) installed file hashes"
$flags = @()
if ($Connected) { $flags += '--connected' }
& python (Join-Path $root "desktop\check_bundle.py") $dir @flags
if ($LASTEXITCODE -ne 0) { throw 'Installed client self-check failed' }
Write-Output $dir
