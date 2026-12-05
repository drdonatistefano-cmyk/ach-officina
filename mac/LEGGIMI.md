# Accensione e spegnimento automatici del Mac di casa (5/12/2026)

Il Mac di casa di Stefano (quello col Chrome delle guide) si accende e si spegne da solo secondo `orari.txt`.
Gli orari li scrive la chat di coordinamento: basta cambiare `orari.txt` qui e il Mac li riprende entro 5 minuti.

- `orari.txt`: gli orari (spiegazione dentro il file). Oggi: acceso 11:55, spento 21:30, tutti i giorni.
- `orari_mac.sh`: il programma che gira sul Mac ogni 5 minuti (servizio `com.ach.orari`, solo bash e comandi di macOS).
- `installa.sh` / `disinstalla.sh`: si lanciano una volta sola dal Terminale del Mac, con la password del Mac.
- `prova_orari_mac.py`: la prova, con pmset, curl e spegnimento finti.

Sul Mac: registro in `/usr/local/ach/orari.log`; accensioni programmate con `pmset -g sched`.
Il Mac deve restare attaccato alla corrente; per riaprire Chrome da solo servono il login automatico e Chrome
fra gli elementi di login dell'utente.
