@echo off
setlocal
cd /d "%~dp0"
if not exist tools\bin\uv.exe python -m pip install --target tools uv
if not exist tools\bin\uv.exe exit /b 1
set "UV_PYTHON_INSTALL_DIR=%CD%\runtime"
if not exist .venv\Scripts\python.exe tools\bin\uv.exe venv .venv --python 3.10 --native-tls
if not exist .venv\Scripts\python.exe exit /b 1
tools\bin\uv.exe pip install --python .venv\Scripts\python.exe --native-tls -r requirements.txt
if errorlevel 1 exit /b 1
call train.cmd
