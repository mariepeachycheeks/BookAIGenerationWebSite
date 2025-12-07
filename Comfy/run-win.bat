@echo off
setlocal
cd /d %~dp0

set PORT=8000
set URL=http://127.0.0.1:%PORT%

REM 1) Démarre ComfyUI
if exist ".\ComfyUI.app" (
  start "" ".\ComfyUI.app\Contents\MacOS\ComfyUI" --listen 127.0.0.1 --port %PORT% --base-directory "%cd%" --user-directory "%cd%\user" --input-directory "%cd%\input" --output-directory "%cd%\output" --extra-model-paths-config "%cd%\config\extra_models_config.yaml"
) else if exist ".\ComfyUI\main.py" (
  start "" python ".\ComfyUI\main.py" --listen 127.0.0.1 --port %PORT% --base-directory "%cd%" --user-directory "%cd%\user" --input-directory "%cd%\input" --output-directory "%cd%\output" --extra-model-paths-config "%cd%\config\extra_models_config.yaml"
) else (
  start "" ComfyUI --listen 127.0.0.1 --port %PORT% --base-directory "%cd%" --user-directory "%cd%\user" --input-directory "%cd%\input" --output-directory "%cd%\output" --extra-model-paths-config "%cd%\config\extra_models_config.yaml"
)

REM 2) Attendre que l’API réponde (PowerShell)
powershell -NoProfile -Command "for($i=0;$i -lt 400;$i++){ try{$r=Invoke-WebRequest -Uri '%URL%/system_stats' -UseBasicParsing -TimeoutSec 2; if($r.StatusCode -eq 200){break}}catch{}; Start-Sleep -Milliseconds 500 }"

REM 3) Lancer le runner
set POSITIVE=%1
if "%POSITIVE%"=="" set POSITIVE=a young girl, blond curly hair, brown eyes, kids illustration, fantasy desert background, lora:COOLKIDS_MERGE_V2.5:1
set NEGATIVE=%2
if "%NEGATIVE%"=="" set NEGATIVE=bad hands, low quality, blurry

python ".\scripts\FairyTailes.py" --positive "%POSITIVE%" --negative "%NEGATIVE%" --seed 3845119537 --steps 40 --cfg 5.0 --width 512 --height 512 --out ".\output"
endlocal
