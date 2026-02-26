@echo off
setlocal
cd /d %~dp0
if exist .venv\Scripts\python.exe (
  echo Existing virtual environment found.
) else (
  py -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Install complete. Next time just run: run.bat
endlocal
