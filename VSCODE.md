# ប្រើ NEXUS DOWNLOADER ក្នុង VS Code

## ត្រូវការ
- [VS Code](https://code.visualstudio.com/)
- [Python 3.10+](https://www.python.org/downloads/) (**ធីក "Add python.exe to PATH"**)
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/) (Windows: `winget install ffmpeg` ក្នុង Command Prompt)

## ជំហាន
1. ក្នុង VS Code: **File → Open Folder** ជ្រើសថតគម្រោងនេះ (ដែលមាន `nexus_downloader.py`)។
   ចុច **Install** ពេលវាស្នើដំឡើង extension **Python**។
2. ចុច **Ctrl+Shift+P** → វាយ `Tasks: Run Task` → ជ្រើស **1) Setup: create .venv + install requirements**
   (ធ្វើម្តងគត់ វាបង្កើត `.venv` និងដំឡើង yt-dlp)។
3. ចុច **Ctrl+Shift+P** → `Python: Select Interpreter` → ជ្រើស `.venv` (`Python 3.x ('.venv')`)។
4. ចុច **F5** ដើម្បីរត់ app (ឬ Task **2) Run app**)។

## Tasks ផ្សេងទៀត (Ctrl+Shift+P → Tasks: Run Task)
| Task | ប្រយោជន៍ |
|---|---|
| 3) Update yt-dlp (nightly) | update ពេល platform (ឧ. TikTok) ដោនឡូតមិនបាន |
| 4) Build: folder app (--onedir) | បង្កើតថត app ក្នុង `dist\NexusDownloader\` |
| 5) Build: single .exe (--onefile) | បង្កើត `.exe` តែមួយ (antivirus អាចរារាំង) |

## កំហុសញឹកញាប់
- **`python` is not recognized**: ដំឡើង Python ម្តងទៀត ហើយធីក "Add to PATH" រួចបិទ-បើក VS Code។
- **Task Setup បរាជ័យលើ Windows ដោយសារ execution policy**: បើកផ្ទាំង Terminal វាយ
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` រួចសាកម្តងទៀត។
- **No module named tkinter** (Linux): `sudo apt install python3-tk`។
- **macOS/Linux**: ប្តូរ `python.defaultInterpreterPath` ក្នុង `.vscode/settings.json` ទៅ `.venv/bin/python`។
