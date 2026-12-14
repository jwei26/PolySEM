@echo off
setlocal
cd /d "%~dp0"
call Find-Python.cmd
if errorlevel 1 goto fail
if not exist wheels mkdir wheels
%POLY_RUN% -m pip download --only-binary=:all: --no-deps --dest wheels --index-url https://download.pytorch.org/whl/cpu torch==2.8.0+cpu || goto fail
%POLY_RUN% -m pip download --only-binary=:all: --dest wheels --find-links=wheels -r build-requirements.txt || goto fail
echo Wheels ready. Transfer the complete folder including wheels.
pause
exit /b 0
:fail
echo Preparation failed. Check Python 3.12 or 3.13 x64 and approved package sources.
pause
exit /b 1
