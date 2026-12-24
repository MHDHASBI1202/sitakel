@echo off
cd /d "%~dp0"
set RASA_TELEMETRY_ENABLED=false
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
.venv\Scripts\python.exe -m rasa train nlu --config config.yml --nlu data --fixed-model-name sitakel --out models
