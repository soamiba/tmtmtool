$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$DistDir = Join-Path $Root "dist"
$AppName = "SanitizerTool"
$IconPath = Join-Path $Root "assets\app.ico"
$ReadmePath = Join-Path $Root "README.txt"

Set-Location $Root

python scripts\make_icon.py

if (-not (Test-Path $IconPath)) {
    throw "Icon not found: $IconPath"
}

python -m PyInstaller `
    --onefile `
    --windowed `
    --clean `
    --name $AppName `
    --icon $IconPath `
    --add-data "$IconPath;assets" `
    src\sanitizer\app.py

$PackageDir = Join-Path $DistDir "SanitizerTool-green"
if (Test-Path $PackageDir) {
    Remove-Item -LiteralPath $PackageDir -Recurse -Force
}

New-Item -ItemType Directory -Path $PackageDir | Out-Null
Copy-Item -LiteralPath (Join-Path $DistDir "$AppName.exe") -Destination $PackageDir
Copy-Item -LiteralPath $ReadmePath -Destination $PackageDir

Compress-Archive -Path (Join-Path $PackageDir "*") -DestinationPath (Join-Path $DistDir "SanitizerTool-green.zip") -Force

Write-Host "Built: $PackageDir"
Write-Host "Zip:   $(Join-Path $DistDir 'SanitizerTool-green.zip')"

