#!/bin/bash
# Toglie la sorveglianza di Chrome (com.ach.sorveglia). Senza sudo.
PL="$HOME/Library/LaunchAgents/com.ach.sorveglia.plist"
launchctl unload "$PL" 2>/dev/null || true
rm -f "$PL"
echo "Sorveglianza di Chrome tolta (il registro resta in ~/Library/Application Support/ach)."
