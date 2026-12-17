# Freigabe A: zehn Netze trainieren, alles bewerten, Generalprobe, fuenfter Blick. Wartet bis -Um und laeuft dann allein.
# Anhalten: Datei daten\argus1\STOPP anlegen (wirkt vor dem Start und zwischen den Schritten). Schlusssterne kommen hier nicht vor.
param([string]$Um = '23:00', [switch]$Probe)
Set-Location (Split-Path $PSScriptRoot)
$env:PYTHONUTF8 = '1'; $env:OMP_NUM_THREADS = '12'
$ordner = 'daten\argus1'; $log = "$ordner\nachtlauf.log"; $zusatz = @()
if ($Probe) { $env:ARGUS_PROBE = '1'; $zusatz = @('probe'); $log = "$ordner\nachtlauf_probe.log" }
function Write-Zeile([string]$t) { [IO.File]::AppendAllText("$PWD\$log", "$(Get-Date -Format 'dd.MM. HH:mm:ss')  $t`r`n", (New-Object Text.UTF8Encoding $false)) }
$ziel = [datetime]::ParseExact($Um, 'HH:mm', $null); if ($ziel -lt (Get-Date).AddMinutes(-1)) { $ziel = $ziel.AddDays(1) }
Write-Zeile "wartet bis $($ziel.ToString('dd.MM. HH:mm'))"
while ((Get-Date) -lt $ziel) { if (Test-Path "$ordner\STOPP") { Write-Zeile 'angehalten'; exit 0 }; Start-Sleep -Seconds 15 }
# Bittet Windows, waehrend dieses Laufs nicht in den Ruhezustand zu gehen (endet mit dem Programm, keine Einstellung wird geaendert)
Add-Type -Name Wach -Namespace Argus -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Argus.Wach]::SetThreadExecutionState([uint32]2147483649)
$ki = '.venv-ki\Scripts\python.exe'; $py = '.venv\Scripts\python.exe'
$schritte = @(
  @('Training', $ki, @('-m', 'argus.endgueltig', 'trainieren')), @('Bewertung', $ki, @('-m', 'argus.endgueltig', 'bewerten')),
  @('Entscheidungsbaeume', $py, @('-m', 'argus.schluss', 'baeume')), @('Ersatzsterne', $py, @('-m', 'argus.schluss', 'vorbereiten', 'ersatz')),
  @('Generalprobe', $ki, @('-m', 'argus.endgueltig', 'schluss', 'ersatz')), @('Auswertung', $py, @('-m', 'argus.schluss', 'auswerten', 'ersatz')),
  @('Fuenfter Blick', $py, @('-m', 'argus.schluss', 'seltenheit')))
foreach ($s in $schritte) {
  if (Test-Path "$ordner\STOPP") { Write-Zeile 'angehalten'; exit 0 }
  Write-Zeile "START $($s[0])"
  $alle = $s[2]; if ($s[1] -eq $ki) { $alle += $zusatz }
  & $s[1] $alle 2>&1 | ForEach-Object { Write-Zeile "   $_" }
  if ($LASTEXITCODE -ne 0) { Write-Zeile "FEHLER in $($s[0]) (Code $LASTEXITCODE)"; exit 1 }
  Write-Zeile "ENDE $($s[0])"
}
Write-Zeile 'ALLES FERTIG'