# --- PULIZIA PROCESSI ESISTENTI ---
Write-Host "Pulizia porte in corso (3000, 8000, 20777)..." -ForegroundColor Magenta
$ports = 3000, 8000, 20777
foreach ($port in $ports) {
    $pids = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess
    $pids += Get-NetUDPEndpoint -LocalPort $port -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess
    foreach ($pid_to_kill in ($pids | Select-Object -Unique)) {
        if ($pid_to_kill -gt 0) {
            Write-Host "Termino processo $pid_to_kill sulla porta $port" -ForegroundColor Gray
            Stop-Process -Id $pid_to_kill -Force -ErrorAction SilentlyContinue
        }
    }
}
# Uccidi eventuali istanze di python residue
Stop-Process -Name "python" -Force -ErrorAction SilentlyContinue

# --- AVVIO SISTEMA ---
Write-Host "Inizializzazione Dashboard (Next.js)..." -ForegroundColor Cyan
# Avvio in finestra separata ma minimizzata per non disturbare
Start-Process powershell -ArgumentList "-Command `"cd dashboard; npm run dev -- -H 0.0.0.0`"" -WindowStyle Minimized

Write-Host "Attendo il server web..." -ForegroundColor Gray
Start-Sleep -Seconds 8
Start-Process "http://localhost:3000"

Write-Host "Avvio Virtual Race Engineer Backend..." -ForegroundColor Yellow
& ".\.venv\Scripts\python.exe" main.py
