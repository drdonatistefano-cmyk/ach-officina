#!/usr/bin/env python3
"""Prova di mac/orari_mac.sh (5/12/2026) con pmset, curl e shutdown finti: accensioni dei prossimi 7 giorni,
data precisa più forte del giorno, giorno «spento», niente doppioni al secondo giro, accensioni tolte quando
l'orario cambia, file rotto che non sostituisce quello buono, spegnimento solo se il Mac era acceso prima."""
import os, subprocess, sys, tempfile, datetime
QUI = os.path.dirname(os.path.abspath(__file__))
male = []
def ts(s): return str(int(datetime.datetime.strptime(s, "%Y-%m-%d %H:%M").timestamp()))
d = tempfile.mkdtemp()
fonte, regpm, regsp = os.path.join(d, "fonte.txt"), os.path.join(d, "pmset.log"), os.path.join(d, "spegni.log")
for nome, corpo in (("pmset", f'echo "$@" >> {regpm}'), ("curl", f'while [ $# -gt 0 ]; do [ "$1" = "-o" ] && cp {fonte} "$2"; shift; done'),
                    ("spegni", f'echo spento >> {regsp}')):
    p = os.path.join(d, nome); open(p, "w").write("#!/bin/bash\n" + corpo + "\n"); os.chmod(p, 0o755)
def giro(adesso, avvio="2026-12-07 08:00"):
    env = dict(os.environ, ACH_CARTELLA=os.path.join(d, "ach"), ACH_PMSET=os.path.join(d, "pmset"), ACH_CURL=os.path.join(d, "curl"),
               ACH_SPEGNI=os.path.join(d, "spegni"), ACH_ADESSO=ts(adesso), ACH_AVVIO=ts(avvio))
    r = subprocess.run(["bash", os.path.join(QUI, "orari_mac.sh")], env=env, capture_output=True, text=True)
    if r.returncode: male.append("il programma si è fermato: " + r.stderr[-200:])
def leggi(f): return open(f).read().splitlines() if os.path.exists(f) else []

# lunedì 7/12/2026 ore 10:00; sabato spento; venerdì 11/12 con orario speciale
open(fonte, "w").write("lun 11:55 15:30\nmar 11:55 15:30\nmer 11:55 15:30\ngio 11:55 15:30\nven 11:55 15:30\nsab spento\ndom 11:55 15:30\n2026-12-11 09:00 10:00  # speciale\n")
giro("2026-12-07 10:00")
sched = [x for x in leggi(regpm) if x.startswith("schedule wakeorpoweron")]
attese = ["12/07/26 11:55:00", "12/08/26 11:55:00", "12/09/26 11:55:00", "12/10/26 11:55:00", "12/11/26 09:00:00", "12/13/26 11:55:00", "12/14/26 11:55:00"]
if sorted(x.split(" ", 2)[2] for x in sched) != attese: male.append("accensioni sbagliate: %s" % sched)
giro("2026-12-07 10:05")
if len([x for x in leggi(regpm) if x.startswith("schedule wakeorpoweron")]) != len(attese): male.append("al secondo giro ha rifatto le accensioni")
# cambio d'orario: martedì spento -> l'accensione di martedì va tolta
_t = open(fonte).read().replace("mar 11:55 15:30", "mar spento"); open(fonte, "w").write(_t)
giro("2026-12-07 10:10")
if "schedule cancel wakeorpoweron 12/08/26 11:55:00" not in leggi(regpm): male.append("accensione di martedì non tolta")
# file rotto: resta quello buono
open(fonte, "w").write("lun 25:00 26:00\n")
giro("2026-12-07 10:15")
if "lun 11:55 15:30" not in open(os.path.join(d, "ach", "orari.txt")).read(): male.append("un file rotto ha sostituito quello buono")
if not any("non valido" in x for x in leggi(os.path.join(d, "ach", "orari.log"))): male.append("file rotto non scritto nel registro")
# spegnimento
if leggi(regsp): male.append("spento prima dell'ora")
giro("2026-12-07 15:35", avvio="2026-12-07 11:56")
if leggi(regsp) != ["spento"]: male.append("non spento alle 15:35")
giro("2026-12-07 18:00", avvio="2026-12-07 17:50")
if len(leggi(regsp)) != 1: male.append("spento anche se acceso a mano dopo l'ora di spegnimento")
giro("2026-12-12 13:00", avvio="2026-12-12 08:00")   # sabato «spento»: acceso a mano, non si spegne
if len(leggi(regsp)) != 1: male.append("spento in un giorno «spento» (era acceso apposta)")
print(f"prova orari mac: {len(male)} problemi")
for m in male: print("  -", m)
sys.exit(1 if male else 0)
