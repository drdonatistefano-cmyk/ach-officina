# Accensione e spegnimento automatici del Mac di casa (5/12/2026)

Il Mac di casa di Stefano (quello col Chrome delle guide) si accende e si spegne da solo secondo `orari.txt`.
Gli orari li scrive la chat di coordinamento: basta cambiare `orari.txt` qui e il Mac li riprende entro 5 minuti.

- `orari.txt`: gli orari (spiegazione dentro il file). Oggi: acceso 11:55, spento 16:00, tutti i giorni (anche nelle Preferenze del Mac, Risparmio Energia → Programma).
- `orari_mac.sh`: il programma che gira sul Mac ogni 5 minuti (servizio `com.ach.orari`, solo bash e comandi di macOS).
- `installa.sh` / `disinstalla.sh`: si lanciano una volta sola dal Terminale del Mac, con la password del Mac.
- `prova_orari_mac.py`: la prova, con pmset, curl e spegnimento finti.

Sul Mac: registro in `/usr/local/ach/orari.log`; accensioni programmate con `pmset -g sched`.
Il Mac deve restare attaccato alla corrente; per riaprire Chrome da solo servono il login automatico e Chrome
fra gli elementi di login dell'utente.

## Sorveglianza di Chrome (5/12/2026)
Il Mac del 2009 ogni tanto si blocca su Chrome (la rotella che gira). `sorveglia_chrome.sh` gira ogni 2 minuti come
servizio dell'utente (`com.ach.sorveglia`): se Chrome non risponde per due giri di fila lo chiude a forza e lo riapre
(Chrome riprende le schede), se è chiuso lo apre; al massimo un riavvio ogni 30 minuti. Si installa una volta, senza sudo:
`curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/installa_sorveglia.sh | bash`
(la prima volta macOS chiede il permesso di controllare Google Chrome: OK). Si toglie con `disinstalla_sorveglia.sh`.
Registro: `~/Library/Application Support/ach/sorveglia.log`. Prova: `prova_sorveglia_chrome.py`.
Se si blocca tutto il Mac (il puntatore non si muove), il programma non può nulla: tasto di accensione tenuto 10 secondi.

## Mac più veloce (5/12/2026)
`velocizza.sh` (lo lancia `installa.sh`, che ora fa tutto in una riga: orari, velocità, sorveglianza di Chrome): niente stop
con l'alimentatore (Chrome resta collegato alle chat), disco sempre pronto, trasparenze e animazioni ridotte (scheda
video del 2009 su schermo 2560x1440), Dashboard spenta, Chrome senza app in sottofondo. Rapporto in
`/usr/local/ach/mac-rapporto.txt`. Il resto si fa in Chrome: una sola chat alla volta, poche schede, Risparmio memoria
acceso (Impostazioni → Prestazioni), estensioni al minimo. La spinta vera sarebbe un disco SSD al posto di quello
meccanico (se il rapporto dice «Solid State: No»).
