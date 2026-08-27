$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$api = Join-Path $repo "services\api"
$python = Join-Path $api ".venv311\Scripts\python.exe"
$workplace = Split-Path -Parent $repo
$modelCache = Join-Path $workplace "tools\hf-cache"
$translationModel = Join-Path $workplace "tools\translation-models\translate-en_zh-1_9"
if (!(Test-Path $python)) { throw "Backend environment missing. Run uv sync --project services/api first." }
if (!(Test-Path (Join-Path $translationModel "model\model.bin"))) { throw "Offline translation model is missing." }

New-Item -ItemType Directory -Force -Path $modelCache | Out-Null
$env:HF_HOME = $modelCache
$env:HUGGINGFACE_HUB_CACHE = Join-Path $modelCache "hub"
$env:LECTUREAI_TRANSLATION_MODEL_PATH = $translationModel
$env:PYTHONUTF8 = "1"

Start-Process -FilePath $python -ArgumentList "-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8000" -WorkingDirectory $api -WindowStyle Hidden
Start-Process -FilePath "npm.cmd" -ArgumentList "run","dev","--prefix","apps/desktop" -WorkingDirectory $repo -WindowStyle Hidden
Write-Output "LectureAI started: http://127.0.0.1:1420/"
