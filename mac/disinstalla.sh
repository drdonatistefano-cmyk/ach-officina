#!/bin/bash
# Toglie dal Mac l'accensione e lo spegnimento automatici.
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/disinstalla.sh | sudo bash
if [ "$(id -u)" != "0" ]; then echo "Serve sudo"; exit 1; fi
launchctl unload /Library/LaunchDaemons/com.ach.orari.plist 2>/dev/null
rm -f /Library/LaunchDaemons/com.ach.orari.plist
if [ -f /usr/local/ach/accensioni.txt ]; then
  while read -r d; do [ -n "$d" ] && pmset schedule cancel wakeorpoweron "$d" 2>/dev/null; done < /usr/local/ach/accensioni.txt
fi
rm -rf /usr/local/ach
echo "Tolto. Accensioni rimaste:"; pmset -g sched
