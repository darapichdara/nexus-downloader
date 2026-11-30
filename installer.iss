; Inno Setup script — បង្កើត NexusDownloader-Setup.exe (ដំឡើងបែបធម្មតា មិនត្រូវការសិទ្ធិ admin)
[Setup]
AppName=NEXUS DOWNLOADER
AppVersion=1.0
AppPublisher=NEXUS
DefaultDirName={autopf}\NexusDownloader
DefaultGroupName=NEXUS DOWNLOADER
OutputDir=installer_out
OutputBaseFilename=NexusDownloader-Setup
SetupIconFile=nexus.ico
UninstallDisplayIcon={app}\NexusDownloader.exe
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create a desktop icon"; GroupDescription: "Shortcuts:"

[Files]
Source: "dist\NexusDownloader\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\NEXUS DOWNLOADER"; Filename: "{app}\NexusDownloader.exe"; IconFilename: "{app}\nexus.ico"
Name: "{autodesktop}\NEXUS DOWNLOADER"; Filename: "{app}\NexusDownloader.exe"; IconFilename: "{app}\nexus.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\NexusDownloader.exe"; Description: "Launch NEXUS DOWNLOADER"; Flags: nowait postinstall skipifsilent
