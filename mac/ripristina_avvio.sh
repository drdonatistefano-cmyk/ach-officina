#!/bin/bash
# Rimette all'avvio i servizi tolti da pulizia_avvio.sh (copie in ~/ach-avvio-tolti/).
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/ripristina_avvio.sh | sudo bash
if [ "$(id -u)" != "0" ]; then echo "Serve sudo"; exit 1; fi
UTENTE="${SUDO_USER:-$(stat -f%Su /dev/console)}"; CASA=$(eval echo ~"$UTENTE"); DEST="$CASA/ach-avvio-tolti"
for p in "$DEST"/utente/*.plist; do [ -f "$p" ] && mv "$p" "$CASA/Library/LaunchAgents/" && chown "$UTENTE" "$CASA/Library/LaunchAgents/$(basename "$p")" && echo "rimesso: $(basename "$p")"; done
for p in "$DEST"/sistema/*.plist; do [ -f "$p" ] && mv "$p" /Library/LaunchDaemons/ && chown root:wheel "/Library/LaunchDaemons/$(basename "$p")" && echo "rimesso: $(basename "$p")"; done
echo "Fatto: ripartono dal prossimo riavvio."
