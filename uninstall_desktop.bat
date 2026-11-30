@echo off
title NEXUS DOWNLOADER - Uninstall
set "APPDIR=%LOCALAPPDATA%\NexusDownloader"

echo This removes the app, its private environment and the shortcuts.
echo Your downloaded videos are NOT touched.
echo.
choice /M "Continue"
if errorlevel 2 exit /b 0

powershell -NoProfile -Command "foreach($d in @([Environment]::GetFolderPath('Desktop'),[Environment]::GetFolderPath('Programs'))){Remove-Item (Join-Path $d 'NEXUS DOWNLOADER.lnk') -ErrorAction SilentlyContinue}"
if exist "%APPDIR%" rmdir /s /q "%APPDIR%"

echo.
echo Done. (Settings kept in %USERPROFILE%\.nexus_downloader - delete that folder to remove them too.)
pause
