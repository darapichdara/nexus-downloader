@echo off
rem បង្កើតឯកសារ NexusDownloader.exe (ចុចពីរដងលើ Windows ដោយមិនត្រូវដំឡើង Python សម្រាប់អ្នកប្រើ)
cd /d "%~dp0"

python -m pip install -U pyinstaller "yt-dlp[default,curl-cffi]"
if errorlevel 1 goto :err

python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name NexusDownloader ^
    --collect-all yt_dlp --collect-all curl_cffi ^
    nexus_downloader.py
if errorlevel 1 goto :err

echo.
echo DONE  ->  dist\NexusDownloader.exe
echo Tip: put ffmpeg.exe next to NexusDownloader.exe so users need nothing else.
pause
exit /b 0

:err
echo Build failed.
pause
exit /b 1
