@echo off
setlocal
cd /d "%~dp0"
call Find-Python.cmd
if errorlevel 1 goto fail
set PIP_NO_INDEX=1
set PIP_DISABLE_PIP_VERSION_CHECK=1
set "P=.buildenv\Scripts\python.exe"
%POLY_RUN% verify_files.py || goto fail
if not exist wheels\*.whl goto fail
if not exist "%P%" (
 %POLY_RUN% -m venv .buildenv
 if errorlevel 1 goto fail
)
"%P%" -m pip --isolated install --no-index --only-binary=:all: --find-links=wheels -r build-requirements.txt || goto fail
"%P%" -m pip check || goto fail
"%P%" build.py %1 || goto fail
echo Build and self-test passed. See dist.
pause
exit /b 0
:fail
echo Build failed. Do not distribute. Check Python 3.12 or 3.13 x64 and wheels.
pause
exit /b 1
