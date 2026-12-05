#!/bin/bash
# Pulizia di Chrome sul Mac di casa (5/12/2026, Stefano: «fallo tu l'ottimizzazione di Chrome»).
# Chiude Chrome con calma (le schede si riaprono), svuota SOLO le cache (file temporanei che Chrome rifà da solo:
# niente password, cronologia, preferiti, accessi o estensioni), poi riapre Chrome. Senza password del Mac:
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/pulizia_chrome.sh | bash
CASA="${ACH_CASA:-$HOME}"
OSASCRIPT="${ACH_OSASCRIPT:-/usr/bin/osascript}"
PGREP="${ACH_PGREP:-/usr/bin/pgrep}"
APRI="${ACH_APRI:-/usr/bin/open}"
P="$CASA/Library/Application Support/Google/Chrome"
prima=$(du -sk "$CASA/Library/Caches/Google/Chrome" "$P" 2>/dev/null | awk '{s+=$1} END {print s+0}')
echo "Chiudo Chrome (le schede si riaprono dopo)…"
"$OSASCRIPT" -e 'tell application "Google Chrome" to quit' >/dev/null 2>&1
i=0; while "$PGREP" -x "Google Chrome" >/dev/null 2>&1 && [ $i -lt 30 ]; do sleep 1; i=$((i + 1)); done
if "$PGREP" -x "Google Chrome" >/dev/null 2>&1; then echo "Chrome non si chiude: chiudilo tu (Cmd+Q) e rilancia il comando."; exit 1; fi
# Solo cartelle di cache, in tutti i profili
rm -rf "$CASA/Library/Caches/Google/Chrome/"* 2>/dev/null
for prof in "$P"/Default "$P"/Profile*; do
  [ -d "$prof" ] || continue
  # NON si toccano le cartelle «Service Worker»: lì vivono anche i programmi delle estensioni (il 5/12 averle
  # svuotate ha lasciato l'estensione di Claude senza risposta finché non è stata ricaricata).
  for c in "Cache" "Code Cache" "GPUCache" "DawnCache" "GrShaderCache"; do
    rm -rf "$prof/$c" 2>/dev/null
  done
done
rm -rf "$P/GrShaderCache" "$P/ShaderCache" "$P/component_crx_cache" 2>/dev/null
dopo=$(du -sk "$CASA/Library/Caches/Google/Chrome" "$P" 2>/dev/null | awk '{s+=$1} END {print s+0}')
echo "Spazio liberato: $(( (prima - dopo) / 1024 )) MB"
"$APRI" -a "Google Chrome"
echo "Fatto: Chrome riaperto. Le prime pagine saranno un po' più lente (rifà le cache), poi più leggero."
