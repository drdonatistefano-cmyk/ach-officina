#!/bin/bash
# Toglie dall'avvio del Mac di casa i programmi superflui trovati dalla diagnosi del 5/12/2026 (Stefano: «Sì»).
# NON cancella niente: ferma i servizi e sposta i loro file di avvio in ~/ach-avvio-tolti/ (si rimettono con
# ripristina_avvio.sh). Le applicazioni restano installate.
# Da lanciare una volta nel Terminale del Mac, con la password del Mac:
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/pulizia_avvio.sh | sudo bash
if [ -z "$ACH_PROVA" ] && [ "$(id -u)" != "0" ]; then echo "Serve sudo: curl -fsSL ...pulizia_avvio.sh | sudo bash"; exit 1; fi
UTENTE="${ACH_UTENTE:-${SUDO_USER:-$(stat -f%Su /dev/console)}}"
CASA="${ACH_CASA:-$(eval echo ~"$UTENTE")}"
RADICE="${ACH_RADICE:-}"                     # per la prova: cartella finta al posto di /
LAUNCHCTL="${ACH_LAUNCHCTL:-/bin/launchctl}"
PKILL="${ACH_PKILL:-/usr/bin/pkill}"
UID_U="${ACH_UID:-$(id -u "$UTENTE")}"
DEST="$CASA/ach-avvio-tolti"
mkdir -p "$DEST/utente" "$DEST/sistema"
# Servizi dell'utente
UTENTE_LISTA="com.amazon.music.startup.plist com.appbox.AppBox.plist com.unionsoftwareonline.AppMonitor.plist
com.microsoft.EdgeUpdater.update-internal.109.0.1518.107.plist com.microsoft.EdgeUpdater.update.plist
com.microsoft.EdgeUpdater.wake.109.0.1518.107.plist com.microsoft.EdgeUpdater.wake.plist"
# Servizi di sistema
SISTEMA_LISTA="com.bizmodeller.mymedia.plist com.trendmicro.TrendCleanerPro.HelperTool.plist"
n=0
for f in $UTENTE_LISTA; do
  p="$CASA/Library/LaunchAgents/$f"
  [ -f "$p" ] || continue
  "$LAUNCHCTL" asuser "$UID_U" "$LAUNCHCTL" unload "$p" 2>/dev/null
  mv "$p" "$DEST/utente/" && echo "tolto dall'avvio: $f" && n=$((n + 1))
done
for f in $SISTEMA_LISTA; do
  p="$RADICE/Library/LaunchDaemons/$f"
  [ -f "$p" ] || continue
  "$LAUNCHCTL" unload "$p" 2>/dev/null
  mv "$p" "$DEST/sistema/" && echo "tolto dall'avvio: $f" && n=$((n + 1))
done
[ -n "$ACH_PROVA" ] || chown -R "$UTENTE" "$DEST" 2>/dev/null
# Chiude quelli in funzione adesso
for nome in CleanerOnePro AppMonitor AppBox "Amazon Music Helper" EdgeUpdater; do "$PKILL" -x "$nome" 2>/dev/null; done
echo
echo "Fatto: $n servizi tolti dall'avvio. Copie in $DEST (per rimetterli: ripristina_avvio.sh)."
echo "Al prossimo riavvio il Mac partirà più leggero. Le applicazioni non sono state disinstallate."
