#!/bin/bash
# Sorveglianza di Chrome sul Mac di casa (5/12/2026, Stefano: «va in blocco, c'è la rotella che gira… potrebbe essere un
# problema durante le finestre in cui decidiamo di accenderlo»).
# Gira ogni 2 minuti come servizio dell'utente (com.ach.sorveglia). Se Chrome è aperto ma non risponde per due giri di
# fila (circa 4 minuti), lo chiude a forza e lo riapre: Chrome ripristina da solo le schede. Se Chrome non è aperto,
# lo apre (serve all'estensione di Claude). Al massimo un riavvio ogni 30 minuti, per non fare girotondi.
# Solo bash 3.2 e comandi di macOS 10.13. Le variabili ACH_* servono alla prova (prova_sorveglia_chrome.py).
CARTELLA="${ACH_CARTELLA:-$HOME/Library/Application Support/ach}"
OSASCRIPT="${ACH_OSASCRIPT:-/usr/bin/osascript}"
PGREP="${ACH_PGREP:-/usr/bin/pgrep}"
PKILL="${ACH_PKILL:-/usr/bin/pkill}"
APRI="${ACH_APRI:-/usr/bin/open}"
ATTESA="${ACH_ATTESA:-30}"          # secondi concessi a Chrome per rispondere
ADESSO="${ACH_ADESSO:-$(date +%s)}"
mkdir -p "$CARTELLA"
REG="$CARTELLA/sorveglia.log"
STATO="$CARTELLA/sorveglia.stato"     # quante volte di fila Chrome non ha risposto
ULTIMO="$CARTELLA/sorveglia.ultimo"   # quando è stato riavviato l'ultima volta

scrivi() { echo "$(date -r "$ADESSO" '+%Y-%m-%d %H:%M') $*" >> "$REG"; }

# Il registro non cresce oltre 500 righe
if [ -f "$REG" ] && [ "$(wc -l < "$REG")" -gt 500 ]; then tail -300 "$REG" > "$REG.tmp" && mv "$REG.tmp" "$REG"; fi

if ! "$PGREP" -x "Google Chrome" >/dev/null 2>&1; then
  scrivi "Chrome chiuso: lo apro"
  "$APRI" -a "Google Chrome"
  echo 0 > "$STATO"
  exit 0
fi

# Chrome risponde? Gli si chiede quante finestre ha; se entro ATTESA secondi non risponde, è bloccato.
"$OSASCRIPT" -e 'tell application "Google Chrome" to count windows' >/dev/null 2>&1 &
PID=$!
RISPOSTA=no
i=0
while [ $i -lt "$ATTESA" ]; do
  if ! kill -0 $PID 2>/dev/null; then wait $PID && RISPOSTA=si; break; fi
  sleep 1; i=$((i + 1))
done
if kill -0 $PID 2>/dev/null; then kill -9 $PID 2>/dev/null; fi

if [ "$RISPOSTA" = si ]; then
  echo 0 > "$STATO"
  exit 0
fi

N=$(( $(cat "$STATO" 2>/dev/null || echo 0) + 1 ))
echo $N > "$STATO"
scrivi "Chrome non risponde (volta $N di fila)"
[ $N -lt 2 ] && exit 0

PRIMA=$(cat "$ULTIMO" 2>/dev/null || echo 0)
if [ $(( ADESSO - PRIMA )) -lt 1800 ]; then
  scrivi "riavviato meno di 30 minuti fa: aspetto"
  exit 0
fi

scrivi "Chrome bloccato: chiusura forzata e riapertura"
"$PKILL" -9 -x "Google Chrome" 2>/dev/null
sleep "${ACH_PAUSA:-5}"
"$APRI" -a "Google Chrome"
echo "$ADESSO" > "$ULTIMO"
echo 0 > "$STATO"
exit 0
