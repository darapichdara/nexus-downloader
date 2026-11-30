# NEXUS DOWNLOADER

កម្មវិធីដោនឡូតវីដេអូ **ទាំងអស់ក្នុងមួយ** មានផ្ទាំងចុច — YouTube · Facebook · TikTok · Instagram និងគេហទំព័រជាង 1000 ផ្សេងទៀត (ប្រើ [yt-dlp](https://github.com/yt-dlp/yt-dlp))។

All-in-one video downloader with a GUI. Up to 8K/4K, auto-paste links, full-profile download, live progress.

## មុខងារ (Features)
- គុណភាព 8K / 4K / 2K / 1080p / 720p / 480p / MP3
- **Auto-paste** link ពី clipboard (+ Auto-start)
- ដោនឡូតទាំង **Profile / Channel / Page** ដោយ link តែមួយ
- ជ្រើសថតរក្សាទុក, ផ្ទុក link ច្រើនពីឯកសារ `.txt`
- ភាគរយ ល្បឿន ETA ទំហំ ជាមួយ animation
- ចងចាំការកំណត់ដោយស្វ័យប្រវត្តិ
- ប៊ូតុង **⟳ Update yt-dlp** ក្នុង app (platform ប្តូរញឹកញាប់ ត្រូវ update ជានិច្ច)

## ចាប់ផ្តើមរហ័ស (Quick start)

### Windows
1. ដំឡើង Python ពី https://www.python.org/downloads/ (**ធីក "Add python.exe to PATH"**)
2. ចុចពីរដង **`run_windows.bat`** — វាដំឡើងអ្វីៗដោយស្វ័យប្រវត្តិ (រួមទាំង ffmpeg តាម winget) ហើយបើក app

### macOS / Linux
```bash
chmod +x run_mac_linux.sh
./run_mac_linux.sh
```
Linux ត្រូវការ: `sudo apt install python3-tk ffmpeg` · macOS: `brew install ffmpeg`

## ចែករំលែកជាមួយអ្នកផ្សេង (Share with others)

**ជម្រើស A — ឯកសារ .exe (អ្នកប្រើមិនត្រូវដំឡើង Python)**
1. លើ Windows ចុចពីរដង **`build_windows.bat`** → បានឯកសារ `dist\NexusDownloader.exe`
2. ដាក់ `ffmpeg.exe` ក្បែរ `NexusDownloader.exe` (ទាញពី https://www.gyan.dev/ffmpeg/builds/) — app រកវាឃើញដោយខ្លួនឯង
3. ផ្ញើថតនោះ (zip) ឱ្យអ្នកផ្សេង

**ជម្រើស B — GitHub (បង្កើតស្វ័យប្រវត្តិ Windows + macOS + Linux)**
1. Upload ថតនេះទៅ GitHub repository
2. ទៅ **Actions → Build NEXUS DOWNLOADER → Run workflow**
3. ទាញយក `.exe` / app ពី Artifacts។ បើ push tag `v1.0` វាបង្កើត Release ឱ្យ។ វាបង្កើតឡើងវិញរាល់ថ្ងៃច័ន្ទជាមួយ yt-dlp ថ្មី

**ជម្រើស C — ផ្ញើថតនេះទាំងមូល** ហើយឱ្យគេចុច `run_windows.bat` / `run_mac_linux.sh`

## ការ Update
- ចុច **⟳ Update yt-dlp** ក្នុង app រួចបិទ-បើក app ឡើងវិញ។ yt-dlp ថ្មីត្រូវរក្សាទុកក្នុង `~/.nexus_downloader/libs` (មិនត្រូវការសិទ្ធិ admin)
- ក្នុងជំនាន់ `.exe` ការ update ក្នុង app ត្រូវការ Python ក្នុងកុំព្យូទ័រ។ បើគ្មាន សូមទាញ `.exe` ជំនាន់ថ្មី (ជម្រើស B)

## TikTok / Instagram / Facebook
វេទិកាទាំងនេះច្រើនតែទប់ស្កាត់ ឬត្រូវការ login៖
1. ដំឡើង extension "Get cookies.txt LOCALLY" ក្នុង Chrome/Edge
2. Login គណនីក្នុងគេហទំព័រនោះ រួច Export `cookies.txt`
3. ក្នុង app ចុច **🍪 cookies.txt** ហើយជ្រើសឯកសារនោះ
- ដាក់ link គណនី (ឧ. `https://www.tiktok.com/@username`) ហើយជ្រើស mode **Full Profile**
- សូមប្រើគណនីបន្ទាប់បន្សំសម្រាប់ cookies ព្រោះ platform អាចដាក់កម្រិតគណនីដែលដោនឡូតច្រើនលើសលប់

## ទីតាំងឯកសារ
- ការកំណត់: `~/.nexus_downloader/config.json`
- វីដេអូលំនាំដើម: `~/Downloads/NexusDownloader/<Platform>/<Uploader>/`

## ការប្រកាសសំខាន់ (Disclaimer)
សូមដោនឡូតតែមាតិការបស់ខ្លួនឯង ឬមាតិកាដែលអ្នកមានសិទ្ធិប្រើ។ អ្នកប្រើទទួលខុសត្រូវចំពោះការគោរពច្បាប់រក្សាសិទ្ធិ និងលក្ខខណ្ឌសេវារបស់ platform នីមួយៗ។
Download only content you own or have permission to save. You are responsible for complying with copyright law and each platform's terms of service.

## ដំឡើងលើ Desktop ជាអចិន្ត្រៃយ៍ (Windows) — ណែនាំ
1. ដំឡើង Python 3.10–3.13 (**ធីក "Add python.exe to PATH"**)
2. ចុចពីរដង **`install_desktop.bat`**
3. បើក **NEXUS DOWNLOADER** ពី Desktop ឬ Start Menu (មាន icon ផ្ទាល់ខ្លួន)

វាចម្លង app ទៅ `%LOCALAPPDATA%\NexusDownloader` បង្កើត environment ឯកជន ដំឡើង yt-dlp (និង ffmpeg តាម winget)
ហើយបង្កើត shortcut។ អាចលុបថតដើមក្រោយដំឡើងរួច។ ដើម្បីដោះចេញ ចុច `uninstall_desktop.bat`។
