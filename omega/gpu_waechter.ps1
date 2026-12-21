# Speicherwächter für GPU-Experimente mit Omega (Anforderung seit dem Absturz am 21.12.2026, siehe GPU_Schutzregeln.md).
#
# Beobachtet jede Sekunde den dedizierten und den gemeinsam genutzten GPU-Speicher (Windows-Zähler „GPU Adapter Memory“), den
# freien Arbeitsspeicher und die zugesagte Speichermenge (Commit). Überschreitet ein Wert seine Grenze, beendet er genau den
# überwachten Prozess (und nur diesen) und schreibt den Grund ins Protokoll. Ohne Grenzverletzung endet er mit dem Prozess.
#
#   powershell -File omega\gpu_waechter.ps1 -Ziel <PID> -Protokoll <datei.csv>
param(
    [Parameter(Mandatory = $true)] [int] $Ziel,
    [Parameter(Mandatory = $true)] [string] $Protokoll,
    [int] $GeteiltZuwachsMB = 2048,      # gemeinsamer GPU-Speicher darf höchstens so viel über dem Ausgangswert liegen
    [int] $MinFreiMB = 6144,             # so viel Arbeitsspeicher muss frei bleiben
    [double] $MaxCommitAnteil = 0.80,    # Commit höchstens dieser Anteil der Commit-Grenze
    [int] $DediziertMaxMB = 15000        # dedizierter GPU-Speicher (RX 9070 XT: 16 GB)
)
$ErrorActionPreference = 'Stop'
function Lies-Werte {
    # GPU-Zähler heißen in jeder Sprache gleich; Arbeitsspeicher und Commit über die sprachunabhängige WMI-Klasse
    $z = (Get-Counter '\GPU Adapter Memory(*)\Dedicated Usage', '\GPU Adapter Memory(*)\Shared Usage').CounterSamples
    $ded = ($z | Where-Object { $_.Path -like '*dedicated usage' } | Measure-Object CookedValue -Maximum).Maximum / 1MB
    $ger = ($z | Where-Object { $_.Path -like '*shared usage' } | Measure-Object CookedValue -Sum).Sum / 1MB
    $m = Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory
    [pscustomobject]@{ Dediziert = [int]$ded; Geteilt = [int]$ger; CommitAnteil = [math]::Round($m.CommittedBytes / $m.CommitLimit, 3)
                       FreiMB = [int]$m.AvailableMBytes }
}
$start = Lies-Werte
"zeit;dediziert_mb;geteilt_mb;commit_anteil;frei_mb;meldung" | Out-File -FilePath $Protokoll -Encoding utf8
"{0};{1};{2};{3};{4};Ausgangswert" -f (Get-Date -Format s), $start.Dediziert, $start.Geteilt, $start.CommitAnteil, $start.FreiMB |
    Out-File -FilePath $Protokoll -Append -Encoding utf8
while (Get-Process -Id $Ziel -ErrorAction SilentlyContinue) {
    $w = Lies-Werte
    $grund = $null
    if ($w.Geteilt -gt $start.Geteilt + $GeteiltZuwachsMB) { $grund = "gemeinsamer GPU-Speicher $($w.Geteilt) MB" }
    elseif ($w.Dediziert -gt $DediziertMaxMB) { $grund = "dedizierter GPU-Speicher $($w.Dediziert) MB" }
    elseif ($w.FreiMB -lt $MinFreiMB) { $grund = "nur $($w.FreiMB) MB Arbeitsspeicher frei" }
    elseif ($w.CommitAnteil -gt $MaxCommitAnteil) { $grund = "Commit bei $($w.CommitAnteil)" }
    "{0};{1};{2};{3};{4};{5}" -f (Get-Date -Format s), $w.Dediziert, $w.Geteilt, $w.CommitAnteil, $w.FreiMB, $(if ($grund) { $grund } else { '' }) |
        Out-File -FilePath $Protokoll -Append -Encoding utf8
    if ($grund) {
        Stop-Process -Id $Ziel -Force
        "{0};;;;;ABBRUCH: {1}" -f (Get-Date -Format s), $grund | Out-File -FilePath $Protokoll -Append -Encoding utf8
        exit 2
    }
    Start-Sleep -Milliseconds 700
}
"{0};;;;;Prozess beendet, keine Grenzverletzung" -f (Get-Date -Format s) | Out-File -FilePath $Protokoll -Append -Encoding utf8
