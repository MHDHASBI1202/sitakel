@echo off
cd /d "%~dp0"
if not exist ".packages\sqlalchemy" (
 python -m pip install --target .packages -r requirements.txt || goto gagal
)
if not defined DATABASE_URL if not exist "database\node_modules\@embedded-postgres\windows-x64\native\bin\pg_ctl.exe" (
 call npm.cmd ci --prefix database || goto gagal
)
if not exist "frontend\dist\index.html" (
 call npm.cmd ci --prefix frontend || goto gagal
 call npm.cmd run build --prefix frontend || goto gagal
)
echo SITAKEL React - http://127.0.0.1:5051
python app.py
:gagal
pause
