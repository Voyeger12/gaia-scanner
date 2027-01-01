#define V GetEnv("GV")
[Setup]
AppId={{6B0C1C52-7E0B-4B57-9C62-5B1F0E1D9A10}
AppName=Gaia Scanner (Prototyp)
AppVersion={#V}
DefaultDirName={autopf}\Gaia Scanner
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=aus
OutputBaseFilename=GaiaScanner-Setup-{#V}
Compression=lzma2/fast
SolidCompression=yes
CloseApplications=force
DisableProgramGroupPage=yes
[Files]
Source: "{#GetEnv('QUELLE')}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[InstallDelete]
Type: filesandordirs; Name: "{app}\*"
[Icons]
Name: "{autoprograms}\Gaia Scanner"; Filename: "{app}\{#GetEnv('START')}"; Parameters: "{#GetEnv('STARTARG')}"
