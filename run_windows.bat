@echo off
rem NEXUS DOWNLOADER - ចុចពីរដងដើម្បីបើក (Windows)
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo [!] Python not found. Install from https://www.python.org/downloads/
    echo     IMPORTANT: tick "Add python.exe to PATH" during install.
    pause
    exit /b 1
)

echo Installing / updating requirements...
python -m pip install -q -U -r requirements.txt

where ffmpeg >nul 2>nul
if errorlevel 1 (
    if not exist "%~dp0ffmpeg.exe" (
        echo ffmpeg not found - trying to install with winget...
        winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
    )
)

where pythonw >nul 2>nul
if errorlevel 1 (
    python nexus_downloader.py
) else (
    start "" pythonw nexus_downloader.py
)
