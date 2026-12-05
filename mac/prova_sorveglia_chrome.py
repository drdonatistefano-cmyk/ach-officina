#!/usr/bin/env python3
"""Prova di mac/sorveglia_chrome.sh (5/12/2026) con osascript, pgrep, pkill e open finti: Chrome chiuso viene aperto;
Chrome che risponde non si tocca; un solo giro senza risposta non basta; due giri di fila lo riavviano; un secondo
riavvio entro 30 minuti non si fa."""
import os, subprocess, tempfile
QUI = os.path.dirname(os.path.abspath(__file__))
male = []
d = tempfile.mkdtemp()
reg = os.path.join(d, "azioni.log")
def finto(nome, corpo):
    p = os.path.join(d, nome); open(p, "w").write("#!/bin/bash\n" + corpo + "\n"); os.chmod(p, 0o755); return p
stato = {"aperto": os.path.join(d, "aperto"), "bloccato": os.path.join(d, "bloccato")}
osa = finto("osascript", f'[ -f {stato["bloccato"]} ] && sleep 10; exit 0')
pgrep = finto("pgrep", f'[ -f {stato["aperto"]} ]')
pkill = finto("pkill", f'echo pkill >> {reg}; rm -f {stato["aperto"]}')
apri = finto("open", f'echo open >> {reg}; touch {stato["aperto"]}')
def giro(adesso):
    env = dict(os.environ, ACH_CARTELLA=os.path.join(d, "ach"), ACH_OSASCRIPT=osa, ACH_PGREP=pgrep, ACH_PKILL=pkill,
               ACH_APRI=apri, ACH_ATTESA="2", ACH_PAUSA="0", ACH_ADESSO=str(adesso))
    r = subprocess.run(["bash", os.path.join(QUI, "sorveglia_chrome.sh")], env=env, capture_output=True, text=True)
    if r.returncode: male.append("si è fermato: " + r.stderr[-200:])
def azioni(): return open(reg).read().split() if os.path.exists(reg) else []
t = 1_800_000_000
giro(t)                                   # Chrome chiuso -> aperto
if azioni() != ["open"]: male.append("Chrome chiuso non è stato aperto: %s" % azioni())
giro(t + 120)                             # risponde -> niente
if azioni() != ["open"]: male.append("Chrome che risponde è stato toccato")
open(stato["bloccato"], "w").close()
giro(t + 240)                             # primo giro senza risposta -> niente
if azioni() != ["open"]: male.append("riavviato dopo un solo giro senza risposta")
giro(t + 360)                             # secondo giro -> riavvio
if azioni() != ["open", "pkill", "open"]: male.append("non riavviato dopo due giri: %s" % azioni())
giro(t + 480); giro(t + 600)              # ancora bloccato, ma meno di 30 minuti dopo -> niente
if azioni() != ["open", "pkill", "open"]: male.append("secondo riavvio entro 30 minuti: %s" % azioni())
giro(t + 2400); giro(t + 2520)            # dopo 30 minuti -> nuovo riavvio ammesso
if azioni().count("pkill") != 2: male.append("dopo 30 minuti non ha riavviato: %s" % azioni())
if subprocess.run(["bash", "-n", os.path.join(QUI, "installa_sorveglia.sh")]).returncode: male.append("installa_sorveglia.sh non è bash valido")
print("\n".join(male) if male else "prova_sorveglia_chrome: tutto bene")
raise SystemExit(1 if male else 0)
