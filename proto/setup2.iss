#define V GetEnv("GV")
[Setup]
AppId={{6B0C1C52-7E0B-4B57-9C62-5B1F0E1D9A11}
AppName=Gaia Scanner (Prototyp 2)
AppVersion={#V}
DefaultDirName={autopf}\Gaia Scanner 2
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=aus
OutputBaseFilename=GS2-{#V}
Compression=lzma2/fast
SolidCompression=yes
CloseApplications=force
DisableProgramGroupPage=yes
[Files]
Source: "{#GetEnv('QUELLE')}\*"; DestDir: "{app}\v{#V}"; Flags: recursesubdirs ignoreversion
[UninstallDelete]
Type: filesandordirs; Name: "{app}"
[Code]
function Aktuell(): String;
var s: AnsiString;
begin
  Result := ''; if LoadStringFromFile(ExpandConstant('{autopf}\Gaia Scanner 2\aktuell.txt'), s) then Result := Trim(String(s));
end;
function InitializeSetup(): Boolean;
var alt, neu: Int64; a: String;
begin
  Result := True; a := Aktuell();
  if (a <> '') and StrToVersion(Copy(a, 2, 20), alt) and StrToVersion('{#V}', neu) and (ComparePackedVersion(neu, alt) < 0) then begin Log('Rueckschritt verweigert'); Result := False; end;
end;
procedure CurStepChanged(s: TSetupStep);
var c: Integer; alt: String;
begin
  if s = ssPostInstall then begin
    alt := Aktuell();
    if Exec(ExpandConstant('{app}\v{#V}\GaiaScanner.exe'), '--selbsttest', '', SW_HIDE, ewWaitUntilTerminated, c) and (c = 0) then begin
      SaveStringToFile(ExpandConstant('{app}\vorige.txt'), alt, False); SaveStringToFile(ExpandConstant('{app}\aktuell.txt'), 'v{#V}', False);
      CreateShellLink(ExpandConstant('{autoprograms}\Gaia Scanner 2.lnk'), 'Gaia Scanner', ExpandConstant('{app}\v{#V}\GaiaScanner.exe'), '', ExpandConstant('{app}'), '', 0, SW_SHOWNORMAL);
    end else begin Log('Selbsttest fehlgeschlagen, alte Version bleibt'); DelTree(ExpandConstant('{app}\v{#V}'), True, True, True); end;
  end;
end;
