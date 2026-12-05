#!/bin/bash
# Accende e spegne da solo il Mac di casa di Stefano secondo mac/orari.txt di ach-officina (5/12/2026).
# Gira come servizio di sistema (LaunchDaemon com.ach.orari, root) all'avvio e ogni 5 minuti:
#  1. scarica orari.txt con curl (se la rete manca usa l'ultima copia buona);
#  2. programma con `pmset schedule wakeorpoweron` le accensioni dei prossimi 7 giorni e toglie quelle non più valide;
#  3. se il Mac era acceso già prima dell'ora di spegnimento di oggi e quell'ora è passata (da non più di 4 ore), lo spegne.
# Solo bash 3.2 e comandi di sistema: va su ogni macOS, anche senza Python. Per le prove in officina i comandi
# si possono sostituire con le variabili ACH_* (stesso programma, date GNU al posto di quelle del Mac).
URL="https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/orari.txt"
CARTELLA="${ACH_CARTELLA:-/usr/local/ach}"
PMSET="${ACH_PMSET:-/usr/bin/pmset}"
CURL="${ACH_CURL:-/usr/bin/curl}"
SPEGNI="${ACH_SPEGNI:-/sbin/shutdown -h now}"
ADESSO="${ACH_ADESSO:-$(date +%s)}"          # secondi
AVANTI=7
FINESTRA=$((4 * 3600))
GIORNI="lun mar mer gio ven sab dom"

# --- date: «secondi -> testo» e «testo -> secondi», sul Mac con date -j, altrove con date GNU ---
if date -j >/dev/null 2>&1 || [ "$(uname)" = "Darwin" ]; then
  fmt() { date -j -r "$1" "+$2"; }
  sec() { date -j -f "%Y-%m-%d %H:%M" "$1" +%s; }
else
  fmt() { date -d "@$1" "+$2"; }
  sec() { date -d "$1" +%s; }
fi

log() { mkdir -p "$CARTELLA"; echo "$(fmt "$ADESSO" '%Y-%m-%d %H:%M') $*" >> "$CARTELLA/orari.log";
        tail -400 "$CARTELLA/orari.log" > "$CARTELLA/orari.log.t" && mv "$CARTELLA/orari.log.t" "$CARTELLA/orari.log"; }

# controlla un file orari: esce con 1 e scrive il motivo se una riga non si capisce
valido() {
  local f="$1" n=0 riga a b c
  while IFS= read -r riga || [ -n "$riga" ]; do
    n=$((n+1)); riga="${riga%%#*}"; set -- $riga
    [ $# -eq 0 ] && continue
    case "$1" in lun|mar|mer|gio|ven|sab|dom) ;; [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) ;; *) echo "riga $n: giorno sconosciuto $1"; return 1;; esac
    if [ $# -eq 2 ] && [ "$2" = "spento" ]; then continue; fi
    [ $# -eq 3 ] || { echo "riga $n non chiara"; return 1; }
    for c in "$2" "$3"; do echo "$c" | grep -Eq '^([01]?[0-9]|2[0-3]):[0-5][0-9]$' || { echo "riga $n: ora non valida $c"; return 1; }; done
    a=$(echo "$2" | awk -F: '{print $1*60+$2}'); b=$(echo "$3" | awk -F: '{print $1*60+$2}')
    [ "$b" -gt "$a" ] || { echo "riga $n: lo spegnimento deve venire dopo l'accensione"; return 1; }
  done < "$f"
  grep -Eq '^(lun|mar|mer|gio|ven|sab|dom|[0-9]{4}-)' "$f" || { echo "nessun orario"; return 1; }
}

# orario di un giorno (AAAA-MM-GG): stampa «HH:MM HH:MM», «spento» o niente; la data precisa vale più del giorno
orario_del() {
  local giorno="$1" f="$2" nome riga
  riga=$(sed 's/#.*//' "$f" | awk -v g="$giorno" '$1==g {r=$0} END {print r}')
  if [ -z "$riga" ]; then
    nome=$(echo $GIORNI | cut -d' ' -f"$(fmt "$(sec "$giorno 12:00")" '%u')")
    riga=$(sed 's/#.*//' "$f" | awk -v g="$nome" '$1==g {r=$0} END {print r}')
  fi
  [ -n "$riga" ] && echo "$riga" | awk '{ if ($2=="spento") print "spento"; else print $2" "$3 }'
}

mkdir -p "$CARTELLA"
BUONO="$CARTELLA/orari.txt"
if $CURL -fsS --max-time 40 -o "$BUONO.nuovo" "$URL" 2>"$CARTELLA/curl.err"; then
  if motivo=$(valido "$BUONO.nuovo"); then mv "$BUONO.nuovo" "$BUONO"; else log "orari.txt nuovo non valido, tengo il vecchio: $motivo"; fi
else
  log "orari.txt non scaricato (rete?), uso l'ultima copia: $(head -c 120 "$CARTELLA/curl.err")"
fi
[ -f "$BUONO" ] || { log "nessun orario disponibile: non faccio niente"; exit 0; }

# 1) accensioni volute nei prossimi giorni (formato di pmset: MM/GG/AA HH:MM:SS)
VOLUTE="$CARTELLA/volute.txt"; : > "$VOLUTE"
i=0
while [ $i -le $AVANTI ]; do
  g=$(fmt $((ADESSO + i * 86400)) '%Y-%m-%d')
  o=$(orario_del "$g" "$BUONO")
  if [ -n "$o" ] && [ "$o" != "spento" ]; then
    t=$(sec "$g ${o%% *}")
    [ "$t" -gt $((ADESSO + 120)) ] && fmt "$t" '%m/%d/%y %H:%M:00' >> "$VOLUTE"
  fi
  i=$((i+1))
done
sort -u "$VOLUTE" -o "$VOLUTE"

# 2) allinea a quelle già programmate da noi (accensioni.txt): toglie le vecchie ancora future, aggiunge le nuove
FATTE="$CARTELLA/accensioni.txt"; touch "$FATTE"; sort -u "$FATTE" -o "$FATTE"
aggiunte=""; tolte=""; : > "$FATTE.nuovo"
while IFS= read -r d; do
  [ -z "$d" ] && continue
  if grep -qxF "$d" "$VOLUTE"; then echo "$d" >> "$FATTE.nuovo"; continue; fi
  td=$(sec "$(echo "$d" | awk '{split($1,a,"/"); print "20"a[3]"-"a[1]"-"a[2]" "substr($2,1,5)}')")
  if [ "$td" -gt "$ADESSO" ]; then $PMSET schedule cancel wakeorpoweron "$d" >/dev/null 2>&1; tolte="$tolte $d;"; fi
done < "$FATTE"
while IFS= read -r d; do
  [ -z "$d" ] && continue
  grep -qxF "$d" "$FATTE.nuovo" && continue
  if out=$($PMSET schedule wakeorpoweron "$d" 2>&1); then echo "$d" >> "$FATTE.nuovo"; aggiunte="$aggiunte $d;"
  else log "pmset non ha accettato $d: $out"; fi
done < "$VOLUTE"
sort -u "$FATTE.nuovo" -o "$FATTE"; rm -f "$FATTE.nuovo"
[ -n "$aggiunte$tolte" ] && log "accensioni: aggiunte${aggiunte:- nessuna} tolte${tolte:- nessuna}"

# 3) spegnimento
oggi=$(fmt "$ADESSO" '%Y-%m-%d')
o=$(orario_del "$oggi" "$BUONO")
if [ -n "$o" ] && [ "$o" != "spento" ]; then
  spe=$(sec "$oggi ${o##* }")
  avvio="${ACH_AVVIO:-$(sysctl -n kern.boottime 2>/dev/null | sed -n 's/.*sec = \([0-9]*\).*/\1/p')}"
  avvio="${avvio:-$ADESSO}"
  if [ "$ADESSO" -ge "$spe" ] && [ "$ADESSO" -le $((spe + FINESTRA)) ] && [ "$avvio" -lt "$spe" ]; then
    log "ora di spegnimento (${o##* }) passata: spengo"
    $SPEGNI
  fi
fi
exit 0
