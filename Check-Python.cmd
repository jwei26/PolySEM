@echo off
setlocal
cd /d "%~dp0"
call Find-Python.cmd
if errorlevel 1 goto fail
echo OK - Python 3.12 or 3.13 x64, pip and venv found.
pause
exit /b 0
:fail
where python 2>nul
pause
exit /b 1
