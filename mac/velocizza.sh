#!/bin/bash
# Mac di casa più veloce (5/12/2026, Stefano: «proviamo a velocizzare il mac»). iMac 27" fine 2009 (8 thread,
# Radeon HD 4850, schermo 2560x1440), macOS 10.13, Chrome 116. Solo impostazioni sicure e reversibili.
# Lo lancia installa.sh; oppure da solo:
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/velocizza.sh | sudo bash
if [ "$(id -u)" != "0" ]; then echo "Serve sudo"; exit 1; fi
U="${SUDO_USER:-$(stat -f %Su /dev/console)}"
come() { sudo -u "$U" -H "$@" 2>/dev/null; }
# 1) corrente: con l'alimentatore non va mai in stop (in stop Chrome si scollega dalle chat), il disco non si ferma
#    (ripartire costa secondi a ogni scheda), lo schermo sì dopo 10 minuti
pmset -c sleep 0 disksleep 0 displaysleep 10 2>/dev/null
pmset -a autorestart 1 2>/dev/null
# 2) meno lavoro alla scheda video del 2009 su uno schermo 2560x1440: niente trasparenze, meno animazioni, niente Dashboard
come defaults write com.apple.universalaccess reduceTransparency -bool true
come defaults write com.apple.universalaccess reduceMotion -bool true
come defaults write com.apple.dashboard mcx-disabled -bool true
come defaults write com.apple.dock launchanim -bool false
come defaults write com.apple.dock expose-animation-duration -float 0.1
come defaults write NSGlobalDomain NSAutomaticWindowAnimationsEnabled -bool false
come killall Dock
# 3) Chrome chiuso = chiuso davvero (niente app ed estensioni in sottofondo)
come defaults write com.google.Chrome BackgroundModeEnabled -bool false
# 4) rapporto breve (il disco è la prima cosa da sapere: se è meccanico è lui il collo di bottiglia)
R=/usr/local/ach/mac-rapporto.txt; mkdir -p /usr/local/ach
{ echo "== $(date '+%Y-%m-%d %H:%M')"; sw_vers | tr '\n' ' '; echo
  diskutil info / | grep -E "Device / Media Name|Solid State|Volume Free Space|Disk Size"
  sysctl -n vm.swapusage; uptime
  echo "-- i 8 programmi che usano più memoria (KB)"; ps -Amco rss,pcpu,comm | head -9
  echo "-- fatto: niente stop con l'alimentatore, disco sempre pronto, trasparenze e animazioni ridotte, Dashboard spenta, Chrome senza sottofondo"
} > "$R" 2>&1
cat "$R"
