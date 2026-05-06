[Setup]
; NOTE: The value of AppId uniquely identifies this application. Do not use the same AppId value in installers for other applications.
AppId={{9F82A2E6-B9F2-4D91-8B3C-9C1D9A7B3E4F}
AppName=Universal Media Downloader
AppVersion=1.0
AppPublisher=Antigravity
DefaultDirName={autopf}\Universal Media Downloader
DefaultGroupName=Universal Media Downloader
AllowNoIcons=yes
; Output folder for the Setup.exe
OutputDir=Output
OutputBaseFilename=UniversalDownloader_Setup
SetupIconFile=yt-download.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; The executable created by PyInstaller
Source: "dist\UniversalMediaDownloader.exe"; DestDir: "{app}"; DestName: "UniversalDownloader.exe"; Flags: ignoreversion
; The application icon
Source: "yt-download.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Universal Media Downloader"; Filename: "{app}\UniversalDownloader.exe"; IconFilename: "{app}\yt-download.ico"
Name: "{autodesktop}\Universal Media Downloader"; Filename: "{app}\UniversalDownloader.exe"; IconFilename: "{app}\yt-download.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\UniversalDownloader.exe"; Description: "{cm:LaunchProgram,Universal Media Downloader}"; Flags: nowait postinstall skipifsilent
