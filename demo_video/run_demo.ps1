$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $repoRoot ".venv\Scripts\python.exe"
$recorder = Join-Path $PSScriptRoot "record_demo.py"

if (-not (Test-Path $python)) {
    throw "Không tìm thấy Python môi trường dự án: $python"
}

& $python $recorder
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
