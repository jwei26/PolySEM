@echo off
set "POLY_RUN="
set "POLY_CHECK=import sys,sysconfig,pip,venv;sys.exit(0 if sys.version_info[:2] in ((3,12),(3,13)) and not sysconfig.get_config_var('Py_GIL_DISABLED') and sysconfig.get_platform()=='win-amd64' else 1)"
if defined POLYSEM_PYTHON call :probe "%POLYSEM_PYTHON%"
if defined VIRTUAL_ENV call :probe "%VIRTUAL_ENV%\Scripts\python.exe"
if defined CONDA_PREFIX call :probe "%CONDA_PREFIX%\python.exe"
call :probe "%LocalAppData%\Programs\Python\Python313\python.exe"
call :probe "%ProgramFiles%\Python313\python.exe"
call :probe "%LocalAppData%\Python\pythoncore-3.13-64\python.exe"
call :probe "C:\Python313\python.exe"
call :probe "%LocalAppData%\Programs\Python\Python312\python.exe"
call :probe "%ProgramFiles%\Python312\python.exe"
call :probe "%LocalAppData%\Python\pythoncore-3.12-64\python.exe"
call :probe "C:\Python312\python.exe"
for /f "delims=" %%P in ('where python.exe python3.exe 2^>nul') do call :probe "%%P"
if defined POLY_RUN goto ready
where py.exe >nul 2>&1
if errorlevel 1 goto missing
py -3.13 -c "%POLY_CHECK%" >nul 2>&1
if errorlevel 1 goto try312
set "POLY_RUN=py -3.13"
goto ready
:try312
py -3.12 -c "%POLY_CHECK%" >nul 2>&1
if errorlevel 1 goto missing
set "POLY_RUN=py -3.12"
:ready
%POLY_RUN% -c "import sys;print('Python:',sys.executable,sys.version.split()[0])"
exit /b %errorlevel%
:probe
if defined POLY_RUN exit /b 0
if not exist "%~1" exit /b 0
if /i "%~dp1"=="%LocalAppData%\Microsoft\WindowsApps\" exit /b 0
"%~1" -c "%POLY_CHECK%" >nul 2>&1
if errorlevel 1 exit /b 0
set POLY_RUN="%~1"
exit /b 0
:missing
echo Python 3.12 or 3.13 x64 with pip and venv was not found.
echo Install Python 3.12 or 3.13 x64 or set POLYSEM_PYTHON to its full python.exe path.
exit /b 1
