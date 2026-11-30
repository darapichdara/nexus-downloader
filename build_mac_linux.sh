#!/usr/bin/env bash
# Build a standalone app (macOS: dist/NexusDownloader.app, Linux: dist/NexusDownloader)
set -e
cd "$(dirname "$0")"

python3 -m pip install -U pyinstaller "yt-dlp[default,curl-cffi]"
python3 -m PyInstaller --noconfirm --clean --onefile --windowed \
    --name NexusDownloader \
    --collect-all yt_dlp --collect-all curl_cffi \
    nexus_downloader.py

echo "DONE -> dist/"
