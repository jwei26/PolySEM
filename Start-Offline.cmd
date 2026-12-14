@echo off
setlocal
cd /d "%~dp0"
call Find-Python.cmd
if errorlevel 1 goto fail
set PIP_NO_INDEX=1
set PIP_DISABLE_PIP_VERSION_CHECK=1
set "P=.venv\Scripts\python.exe"
if not exist "%P%" (
 %POLY_RUN% -m venv .venv
 if errorlevel 1 goto fail
)
"%P%" -c "import torch,skimage,sklearn,PIL,numpy,scipy; assert torch.__version__.split('+')[0]=='2.8.0'" 2>nul
if errorlevel 1 (
 if not exist wheels\*.whl goto fail
 "%P%" -m pip --isolated install --no-index --only-binary=:all: --find-links=wheels -r offline.txt
 if errorlevel 1 goto fail
)
"%P%" -m pip check || goto fail
"%P%" app.py
pause
exit /b 0
:fail
echo Check Python 3.12 or 3.13 x64, write permission and the complete wheels folder.
pause
exit /b 1
