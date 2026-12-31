@echo off
setlocal
cd /d "%~dp0"
python -m pip install --upgrade pyinstaller || goto :fail
python -m PyInstaller --onefile --noconsole --name WindowsDefenderSvc run.py --paths . || goto :fail
echo.
echo OK: dist\WindowsDefenderSvc.exe
goto :eof
:fail
echo.
echo FALHOU
exit /b 1