#!/bin/bash
# Diagnosi del Mac di casa (5/12/2026, Stefano: «sei in grado di farmi una diagnosi di quel Mac?»).
# SOLO LETTURA: non cambia niente. Raccoglie modello, memoria, disco, processi che pesano, elementi di avvio, stato di
# Chrome; scrive una pagina in ~/Library/Application Support/ach/diagnosi/ e la apre su http://localhost:8765 per 20
# minuti, così Claude la legge dal Chrome del Mac. Nessun file personale, nessun dato esce dal Mac.
# Da lanciare dal Terminale del Mac, senza sudo:
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/diagnosi.sh | bash
DIR="$HOME/Library/Application Support/ach/diagnosi"
mkdir -p "$DIR"
OUT="$DIR/index.html"
sez() { echo "<h2>$1</h2><pre>"; }
fine() { echo "</pre>"; }
esc() { sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }
echo "Raccolgo i dati (circa un minuto)…"
{
echo "<!doctype html><meta charset=utf-8><title>Diagnosi Mac</title><body><h1>Diagnosi Mac $(date '+%Y-%m-%d %H:%M')</h1>"
sez "Sistema"; { sw_vers; echo "modello: $(sysctl -n hw.model)"; echo "processore: $(sysctl -n machdep.cpu.brand_string)"; echo "core: $(sysctl -n hw.ncpu)"; echo "memoria (GB): $(( $(sysctl -n hw.memsize) / 1073741824 ))"; uptime; } 2>&1 | esc; fine
sez "Disco"; { df -h /; diskutil info / | egrep -i 'Device / Media Name|Solid State|SMART|File System Personality|Volume Free Space|Disk Size|Encrypted|FileVault'; } 2>&1 | esc; fine
sez "Memoria e swap"; { sysctl vm.swapusage; memory_pressure 2>/dev/null | tail -3; vm_stat | head -12; } 2>&1 | esc; fine
sez "Processi che usano più memoria"; top -l 1 -o mem -n 15 -stats pid,command,mem,cpu 2>&1 | tail -16 | esc; fine
sez "Processi che usano più processore (seconda misura)"; top -l 2 -o cpu -n 12 -stats pid,command,cpu,mem 2>&1 | tail -13 | esc; fine
sez "Elementi di login"; osascript -e 'tell application "System Events" to get the name of every login item' 2>&1 | esc; fine
sez "Servizi che partono all'avvio"; { ls ~/Library/LaunchAgents 2>/dev/null; echo "---"; ls /Library/LaunchAgents /Library/LaunchDaemons 2>/dev/null; } | esc; fine
sez "Chrome"; {
  /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version 2>/dev/null
  P="$HOME/Library/Application Support/Google/Chrome"
  echo "estensioni installate: $(ls "$P/Default/Extensions" 2>/dev/null | wc -l)"
  echo "spazio del profilo: $(du -sh "$P" 2>/dev/null | cut -f1)"
  echo "cache di Chrome: $(du -sh "$HOME/Library/Caches/Google/Chrome" 2>/dev/null | cut -f1)"
  echo "processi di Chrome aperti: $(pgrep -f 'Google Chrome' | wc -l)"
} 2>&1 | esc; fine
sez "Spazio occupato da cache e registri"; { du -sh ~/Library/Caches 2>/dev/null; du -sh ~/Library/Logs 2>/dev/null; du -sh ~/.Trash 2>/dev/null; } | esc; fine
sez "Indicizzazione Spotlight e risparmio energia"; { mdutil -s / 2>&1; pmset -g | egrep 'sleep|hibernatemode|powernap|autorestart'; pmset -g sched; } 2>&1 | esc; fine
sez "Ultimi blocchi (rapporti di arresto e di blocco, solo i nomi)"; ls -t ~/Library/Logs/DiagnosticReports /Library/Logs/DiagnosticReports 2>/dev/null | egrep -i 'hang|crash|panic|spin' | head -20 | esc; fine
sez "Registro di accensione e sorveglianza"; { tail -5 /usr/local/ach/orari.log 2>/dev/null; tail -5 "$HOME/Library/Application Support/ach/sorveglia.log" 2>/dev/null; } | esc; fine
echo "</body>"
} > "$OUT"
cd "$DIR" || exit 1
# Pagina su localhost per 20 minuti (python di sistema di macOS 10.13)
# solo su 127.0.0.1: dagli altri computer della casa non si vede
if command -v python3 >/dev/null 2>&1; then
  nohup python3 -m http.server 8765 --bind 127.0.0.1 >/dev/null 2>&1 &
else
  nohup /usr/bin/python -c 'import BaseHTTPServer,SimpleHTTPServer; BaseHTTPServer.HTTPServer(("127.0.0.1",8765),SimpleHTTPServer.SimpleHTTPRequestHandler).serve_forever()' >/dev/null 2>&1 &
fi
PID=$!
nohup bash -c "sleep 1200; kill $PID" >/dev/null 2>&1 &
echo "Fatto. La diagnosi è su http://localhost:8765 per 20 minuti (e resta in $OUT)."
