#!/bin/bash
# Installa sul Mac di casa l'accensione e lo spegnimento automatici (5/12/2026).
# Da lanciare UNA volta nel Terminale del Mac, con la password del Mac:
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/installa.sh | sudo bash
set -e
if [ "$(id -u)" != "0" ]; then echo "Serve sudo: curl -fsSL ...installa.sh | sudo bash"; exit 1; fi
BASE=https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac
mkdir -p /usr/local/ach
curl -fsSL "$BASE/orari_mac.sh" -o /usr/local/ach/orari_mac.sh
chmod 755 /usr/local/ach/orari_mac.sh
cat > /Library/LaunchDaemons/com.ach.orari.plist <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.ach.orari</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>/usr/local/ach/orari_mac.sh</string></array>
  <key>RunAtLoad</key><true/>
  <key>StartInterval</key><integer>300</integer>
  <key>StandardOutPath</key><string>/usr/local/ach/servizio.log</string>
  <key>StandardErrorPath</key><string>/usr/local/ach/servizio.log</string>
</dict>
</plist>
PLIST
chown root:wheel /Library/LaunchDaemons/com.ach.orari.plist
chmod 644 /Library/LaunchDaemons/com.ach.orari.plist
# Con l'alimentatore il Mac non va in stop (sennò all'ora di spegnimento dormirebbe invece di spegnersi),
# e dopo un'interruzione di corrente si riaccende da solo.
pmset -c sleep 0
pmset -a autorestart 1 2>/dev/null || true
launchctl unload /Library/LaunchDaemons/com.ach.orari.plist 2>/dev/null || true
launchctl load /Library/LaunchDaemons/com.ach.orari.plist
sleep 5
# 5/12/2026: nella stessa riga anche il Mac più veloce (velocizza.sh) e la sorveglianza di Chrome (come utente)
curl -fsSL "$BASE/velocizza.sh" | bash || true
U="${SUDO_USER:-$(stat -f %Su /dev/console)}"
sudo -u "$U" -H bash -c "curl -fsSL $BASE/installa_sorveglia.sh | bash" || true
echo
echo "Fatto. Accensioni programmate (pmset -g sched):"
pmset -g sched
echo
echo "Registro: /usr/local/ach/orari.log"
tail -5 /usr/local/ach/orari.log 2>/dev/null || true
