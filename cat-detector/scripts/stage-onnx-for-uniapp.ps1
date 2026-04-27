# 下载 onnxruntime-android AAR 并复制到 Uni-app 原生插件目录，避免 ClassNotFoundException: ai.onnxruntime.*
# 用法（在项目根或本脚本所在目录执行）:
#   powershell -ExecutionPolicy Bypass -File scripts/stage-onnx-for-uniapp.ps1

$ErrorActionPreference = "Stop"
$version = "1.17.3"
$url = "https://repo1.maven.org/maven2/com/microsoft/onnxruntime/onnxruntime-android/$version/onnxruntime-android-$version.aar"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Resolve-Path (Join-Path $scriptRoot "..\..")
$targetDir = Join-Path $repoRoot "app\nativeplugins\dog-detector\android"
$outFile = Join-Path $targetDir "onnxruntime-android-$version.aar"

New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
Write-Host "Downloading: $url"
Invoke-WebRequest -Uri $url -OutFile $outFile -UseBasicParsing
Write-Host "Saved: $outFile"
Write-Host "Next: rebuild custom debug base / cloud package, reinstall APK."
