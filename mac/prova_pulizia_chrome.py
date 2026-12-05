#!/usr/bin/env python3
"""Prova di mac/pulizia_chrome.sh (5/12/2026): cancella solo le cache, lascia password, cronologia, preferiti,
estensioni e cookie; non tocca niente se Chrome non si chiude."""
import os, subprocess, tempfile
QUI = os.path.dirname(os.path.abspath(__file__)); male = []
def prepara():
    d = tempfile.mkdtemp(); casa = os.path.join(d, "casa"); P = os.path.join(casa, "Library/Application Support/Google/Chrome")
    for f in ["Default/Cache/a", "Default/Code Cache/b", "Default/GPUCache/c", "Default/Login Data", "Default/History",
              "Default/Bookmarks", "Default/Cookies", "Default/Extensions/x/1/manifest.json", "Profile 1/Cache/d",
              "Profile 1/Bookmarks", "Default/Service Worker/CacheStorage/e", "Default/Service Worker/Database/f"]:
        p = os.path.join(P, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write("x" * 2000)
    c = os.path.join(casa, "Library/Caches/Google/Chrome/Default/Cache/g"); os.makedirs(os.path.dirname(c)); open(c, "w").write("x")
    return d, casa, P
def finto(d, nome, corpo):
    p = os.path.join(d, nome); open(p, "w").write("#!/bin/bash\n" + corpo + "\n"); os.chmod(p, 0o755); return p
d, casa, P = prepara()
env = dict(os.environ, ACH_CASA=casa, ACH_OSASCRIPT=finto(d, "osa", "exit 0"), ACH_PGREP=finto(d, "pgrep", "exit 1"),
           ACH_APRI=finto(d, "open", f"touch {d}/aperto"))
r = subprocess.run(["bash", os.path.join(QUI, "pulizia_chrome.sh")], env=env, capture_output=True, text=True)
if r.returncode: male.append("errore: " + r.stderr)
for f in ["Default/Login Data", "Default/History", "Default/Bookmarks", "Default/Cookies", "Default/Extensions/x/1/manifest.json",
          "Profile 1/Bookmarks", "Default/Service Worker/Database/f", "Default/Service Worker/CacheStorage/e"]:
    if not os.path.exists(os.path.join(P, f)): male.append("cancellato per sbaglio: " + f)
for f in ["Default/Cache", "Default/Code Cache", "Default/GPUCache", "Profile 1/Cache"]:
    if os.path.exists(os.path.join(P, f)): male.append("cache rimasta: " + f)
if os.listdir(os.path.join(casa, "Library/Caches/Google/Chrome")): male.append("cache di sistema rimasta")
if not os.path.exists(os.path.join(d, "aperto")): male.append("Chrome non riaperto")
# Chrome che non si chiude: niente cancellato
d, casa, P = prepara()
env.update(ACH_CASA=casa, ACH_PGREP=finto(d, "pgrep", "exit 0"))
subprocess.run(["bash", "-c", "sleep 0"]); env["PATH"] = os.environ["PATH"]
r = subprocess.run(["timeout", "60", "bash", os.path.join(QUI, "pulizia_chrome.sh")], env=env, capture_output=True, text=True)
if os.path.exists(os.path.join(P, "Default/Cache")) is False: male.append("ha cancellato con Chrome aperto")
print("\n".join(male) if male else "prova_pulizia_chrome: tutto bene"); raise SystemExit(1 if male else 0)
