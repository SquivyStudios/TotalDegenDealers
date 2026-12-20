@echo off
setlocal
cd /d "%~dp0"
where py.exe >nul 2>nul
if errorlevel 1 goto python
py -3 -I "%~dp0publish.py"
goto end
:python
where python.exe >nul 2>nul
if errorlevel 1 goto missing
python -I "%~dp0publish.py"
goto end
:missing
echo Install Python 3 from https://www.python.org/downloads/windows/
:end
pause
