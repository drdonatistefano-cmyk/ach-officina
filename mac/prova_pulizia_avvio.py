#!/usr/bin/env python3
"""Prova di mac/pulizia_avvio.sh (5/12/2026): sposta (non cancella) solo i servizi dell'elenco, lascia gli altri
(Dropbox, Chrome, sorveglianza Ach), non si ferma se un file manca."""
import os, subprocess, tempfile
QUI = os.path.dirname(os.path.abspath(__file__))
d = tempfile.mkdtemp(); casa = os.path.join(d, "casa"); radice = os.path.join(d, "radice")
la = os.path.join(casa, "Library/LaunchAgents"); ld = os.path.join(radice, "Library/LaunchDaemons")
os.makedirs(la); os.makedirs(ld)
for f in ["com.amazon.music.startup.plist", "com.microsoft.EdgeUpdater.wake.plist", "com.dropbox.DropboxMacUpdate.agent.plist",
          "com.ach.sorveglia.plist", "com.google.keystone.agent.plist"]:
    open(os.path.join(la, f), "w").write("x")
for f in ["com.bizmodeller.mymedia.plist", "com.wdc.WDPrivilegedHelper.plist"]:
    open(os.path.join(ld, f), "w").write("x")
finto = os.path.join(d, "finto"); open(finto, "w").write("#!/bin/bash\nexit 0\n"); os.chmod(finto, 0o755)
env = dict(os.environ, ACH_PROVA="1", ACH_UTENTE="prova", ACH_CASA=casa, ACH_RADICE=radice, ACH_LAUNCHCTL=finto, ACH_PKILL=finto, ACH_UID="501", ACH_ROOT="si")
r = subprocess.run(["bash", os.path.join(QUI, "pulizia_avvio.sh")], env=env, capture_output=True, text=True)
male = []
if r.returncode: male.append("errore: " + r.stderr)
restano = sorted(os.listdir(la)) + sorted(os.listdir(ld))
if restano != ["com.ach.sorveglia.plist", "com.dropbox.DropboxMacUpdate.agent.plist", "com.google.keystone.agent.plist", "com.wdc.WDPrivilegedHelper.plist"]:
    male.append("restano: %s" % restano)
tolti = sorted(os.listdir(os.path.join(casa, "ach-avvio-tolti/utente"))) + sorted(os.listdir(os.path.join(casa, "ach-avvio-tolti/sistema")))
if tolti != ["com.amazon.music.startup.plist", "com.microsoft.EdgeUpdater.wake.plist", "com.bizmodeller.mymedia.plist"]:
    male.append("spostati: %s" % tolti)
if "3 servizi tolti" not in r.stdout: male.append("conteggio sbagliato: " + r.stdout)
for s in ("pulizia_avvio.sh", "ripristina_avvio.sh"):
    if subprocess.run(["bash", "-n", os.path.join(QUI, s)]).returncode: male.append(s + " non è bash valido")
# senza password: solo i servizi dell'utente
import shutil
for f in ["com.appbox.AppBox.plist"]: open(os.path.join(la, f), "w").write("x")
open(os.path.join(ld, "com.trendmicro.TrendCleanerPro.HelperTool.plist"), "w").write("x")
env["ACH_ROOT"] = "no"
r = subprocess.run(["bash", os.path.join(QUI, "pulizia_avvio.sh")], env=env, capture_output=True, text=True)
if "com.appbox.AppBox.plist" in os.listdir(la): male.append("senza password non ha tolto il servizio dell'utente")
if "com.trendmicro.TrendCleanerPro.HelperTool.plist" not in os.listdir(ld) or "resta (serve la password" not in r.stdout:
    male.append("senza password ha toccato un servizio di sistema o non l'ha detto")
print("\n".join(male) if male else "prova_pulizia_avvio: tutto bene"); raise SystemExit(1 if male else 0)
