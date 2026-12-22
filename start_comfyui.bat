@echo off
setlocal
rem Starts, restarts and quits ComfyUI on its own, without the kobold launcher (user, 2026-11-04).
rem The menu and everything it does is in start_comfyui.py beside this file; ComfyUI's own Python runs it.
rem ComfyUI's output goes to logs\comfyui_<date>_<hhmmss>_start_bat.log.
rem Works from wherever it sits (user, 2026-11-05). This file runs on Windows alone, so it is the one that checks
rem Python itself: when ComfyUI's own Python cannot run, it finds a plain Python, offers to install one, and hands
rem over to start_comfyui_setup.py, which offers the other missing parts.
for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "VENV_PY=%ROOT%\app_cabinet\comfyui\venv\Scripts\python.exe"

"%VENV_PY%" -c "import sys" >nul 2>&1
if not errorlevel 1 goto run

echo.
echo   ComfyUI's own Python folder is missing or does not work on this PC.
call :find_python
if defined BASE_PY goto setup

echo.
echo   MISSING: Python 3.13. ComfyUI and this start file run on it.
echo   It comes from its maker, through Windows' installer tool.
set "ANSWER="
echo   Download and install Python 3.13?
echo     1. Yes
echo     2. No
set /p "ANSWER=  Choose [1-2]: "
if not "%ANSWER%"=="1" goto no_python
where winget >nul 2>&1
if errorlevel 1 goto no_winget
call winget install --id Python.Python.3.13 --exact
call :find_python
if defined BASE_PY goto setup
echo.
echo   Python 3.13 still cannot be found. Close this window, start it again, and it will look once more.
goto end

:setup
"%BASE_PY%" "%~dp0start_comfyui_setup.py"
"%VENV_PY%" -c "import sys" >nul 2>&1
if errorlevel 1 goto no_venv
set "FREEDOM_PARTS_CHECKED=1"

:run
"%VENV_PY%" "%~dp0start_comfyui.py"
rem A normal end (menu e or 6) closes the window (user, 2026-11-19: "menu choice e should be shutting down comfy,
rem tail, and window"). Only an error stops at "pause", so its message stays readable.
if not errorlevel 1 exit /b 0
goto end

:no_winget
echo.
echo   This PC does not have Windows' installer tool (winget).
echo   Please install Python 3.13 from https://www.python.org/downloads/ and start this again.
goto end

:no_python
echo.
echo   ComfyUI cannot start without Python. Nothing was changed.
goto end

:no_venv
echo.
echo   ComfyUI's Python folder is still not working, so ComfyUI cannot start. See the screen above.

:end
pause
exit /b

:find_python
set "BASE_PY="
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set "BASE_PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if defined BASE_PY exit /b
if exist "%ProgramFiles%\Python313\python.exe" set "BASE_PY=%ProgramFiles%\Python313\python.exe"
if defined BASE_PY exit /b
for /f "delims=" %%I in ('py -3.13 -c "import sys;print(sys.executable)" 2^>nul') do set "BASE_PY=%%I"
if defined BASE_PY exit /b
for /f "delims=" %%I in ('python -c "import sys;assert sys.version_info[:2]==(3,13);print(sys.executable)" 2^>nul') do set "BASE_PY=%%I"
exit /b
