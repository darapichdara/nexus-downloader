@echo off
setlocal
title NEXUS DOWNLOADER - Installer
set "SRC=%~dp0"
set "APPDIR=%LOCALAPPDATA%\NexusDownloader"

echo ==============================================
echo   NEXUS DOWNLOADER - Desktop installer
echo ==============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [!] Python not found.
    echo     Install Python 3.10-3.13 from https://www.python.org/downloads/
    echo     and tick "Add python.exe to PATH", then run this file again.
    pause
    exit /b 1
)

echo [1/4] Copying app files to %APPDIR% ...
if not exist "%APPDIR%" mkdir "%APPDIR%"
copy /Y "%SRC%nexus_downloader.py" "%APPDIR%\" >nul
copy /Y "%SRC%requirements.txt" "%APPDIR%\" >nul
copy /Y "%SRC%nexus.ico" "%APPDIR%\" >nul

echo [2/4] Creating private Python environment ...
if not exist "%APPDIR%\venv\Scripts\pythonw.exe" python -m venv "%APPDIR%\venv"
if not exist "%APPDIR%\venv\Scripts\pythonw.exe" (
    echo [!] Could not create the environment.
    pause
    exit /b 1
)

echo [3/4] Installing yt-dlp (this can take a minute) ...
"%APPDIR%\venv\Scripts\python.exe" -m pip install -q -U pip
"%APPDIR%\venv\Scripts\python.exe" -m pip install -q -U -r "%APPDIR%\requirements.txt"
if errorlevel 1 (
    echo     curl-cffi could not be installed, installing yt-dlp only ...
    "%APPDIR%\venv\Scripts\python.exe" -m pip install -q -U yt-dlp
)

where ffmpeg >nul 2>nul
if errorlevel 1 (
    echo     ffmpeg not found - installing with winget ...
    winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
)

echo [4/4] Creating Desktop and Start Menu shortcuts ...
powershell -NoProfile -ExecutionPolicy Bypass -File "%SRC%create_shortcuts.ps1" -AppDir "%APPDIR%"
ie4uinit.exe -show >nul 2>nul

echo.
echo ==============================================
echo   DONE!  Open "NEXUS DOWNLOADER" from your
echo   Desktop or the Start Menu.
echo   If ffmpeg was just installed, sign out and
echo   sign in once so Windows picks it up.
echo ==============================================
pause
