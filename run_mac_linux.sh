#!/usr/bin/env bash
# NEXUS DOWNLOADER - run on macOS / Linux
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[!] python3 not found. Install Python 3 first (https://www.python.org/downloads/)."
  exit 1
fi

if ! python3 -c "import tkinter" >/dev/null 2>&1; then
  echo "[!] tkinter missing."
  echo "    Ubuntu/Debian: sudo apt install python3-tk"
  echo "    macOS: install Python from python.org (includes Tk)"
  exit 1
fi

python3 -m pip install -q -U -r requirements.txt --break-system-packages 2>/dev/null \
  || python3 -m pip install -q -U -r requirements.txt

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "[!] ffmpeg not found. macOS: brew install ffmpeg   |   Ubuntu: sudo apt install ffmpeg"
fi

python3 nexus_downloader.py
