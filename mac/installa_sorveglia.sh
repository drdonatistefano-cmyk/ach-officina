#!/bin/bash
# Installa sul Mac di casa la sorveglianza di Chrome (5/12/2026): se Chrome resta bloccato (rotella che gira) per circa
# 4 minuti, viene chiuso a forza e riaperto, con le sue schede. Da lanciare UNA volta nel Terminale del Mac,
# dall'utente di tutti i giorni (senza sudo):
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/installa_sorveglia.sh | bash
# La prima volta macOS chiede «osascript vuole controllare Google Chrome»: rispondere OK.
set -e
if [ "$(id -u)" = "0" ]; then echo "Lancialo senza sudo, dall'utente di tutti i giorni."; exit 1; fi
BASE=https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac
DIR="$HOME/Library/Application Support/ach"
mkdir -p "$DIR" "$HOME/Library/LaunchAgents"
curl -fsSL "$BASE/sorveglia_chrome.sh" -o "$DIR/sorveglia_chrome.sh"
chmod 755 "$DIR/sorveglia_chrome.sh"
PL="$HOME/Library/LaunchAgents/com.ach.sorveglia.plist"
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.ach.sorveglia</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$DIR/sorveglia_chrome.sh</string></array>
  <key>RunAtLoad</key><true/>
  <key>StartInterval</key><integer>120</integer>
</dict>
</plist>
PLIST
launchctl unload "$PL" 2>/dev/null || true
launchctl load "$PL"
# Prima prova subito, così macOS chiede adesso il permesso di controllare Chrome
/usr/bin/osascript -e 'tell application "Google Chrome" to count windows' >/dev/null 2>&1 || true
echo "Fatto. Registro: $DIR/sorveglia.log"
