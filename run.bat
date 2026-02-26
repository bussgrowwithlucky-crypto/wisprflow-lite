@echo off
setlocal
cd /d %~dp0
if not exist .venv\Scripts\python.exe (
  echo First-time setup required. Running install_once.bat...
  call install_once.bat
)
call .venv\Scripts\activate
python app.py
endlocal
