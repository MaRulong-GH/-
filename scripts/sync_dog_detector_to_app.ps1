$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent
$srcDir = Join-Path $repo "dog-detector\android\build\outputs\aar"
$dstDir = Join-Path $repo "app\nativeplugins\dog-detector\android"
if (-not (Test-Path $srcDir)) {
  Write-Error "Missing folder: $srcDir (run assembleRelease in dog-detector/android first)"
}
$src = Get-ChildItem -Path $srcDir -Filter "*release*.aar" | Select-Object -First 1
if (-not $src) {
  Write-Error "No *release*.aar under $srcDir"
}
$dst = Join-Path $dstDir "dog-detector-release.aar"
New-Item -ItemType Directory -Force -Path $dstDir | Out-Null
Copy-Item -Force $src.FullName $dst
Write-Host "OK: $dst (from $($src.Name))"
