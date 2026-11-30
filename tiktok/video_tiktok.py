#!/usr/bin/env python3
"""Video per TikTok delle guide (profilo TikTok: @achevents.com, su redazione@achevents.com) (30/11/2026, Stefano: «devi fare dei video più tarati al pubblico di TikTok, giovani,
magari usa marketing, tecniche di comunicazione sociale e psicologia»).

Video verticali 1080×1920, 15-18 secondi, senza musica (il suono di tendenza si aggiunge nell'app di TikTok: i suoni
della sua libreria sono già autorizzati e spingono il video). Dati veri di Ach's Events, niente immagini di altri.
Tecniche usate (per i giovani su TikTok):
  - aggancio nel primo secondo: domanda diretta o «POV», testo enorme, movimento subito (chi scorre decide in 1 s);
  - curiosità aperta: conto alla rovescia 5→1 con «resta fino alla n.1», barra di avanzamento in cima (si guarda fino in fondo);
  - urgenza concreta e vera: giorno e ora precisi, «solo sabato», «ultimi giorni» (paura di perderselo);
  - identità e problema sentito: «sei al verde», «non sai dove andare» (ci si riconosce e si condivide);
  - richieste che il programma premia: «salvalo», «tagga chi viene con te», «mandalo a…» (salvataggi e condivisioni);
  - chiusura che riporta all'inizio (il video ricomincia senza stacco: più visualizzazioni complete).
Scrive in una cartella: i video .mp4 e didascalie.txt (testo e hashtag da incollare).

Uso: python3 strumenti/video_tiktok.py CARTELLA [--citta Bologna] [--dal 2026-12-04 --al 2026-12-06]   (senza --citta: tutte e sette)
Prove: strumenti/prove_video_tiktok.py (senza video: scelta degli eventi e testi).
"""
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta

from PIL import Image, ImageDraw, ImageFilter, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
EVENTS = os.environ.get('EVENTI_DIR') or os.path.join(os.path.dirname(os.path.dirname(QUI)), 'eventi-bologna')
W, H, FPS = 1080, 1920, 30
_CAR = os.environ.get('VIDEO_CARATTERI', '')
def _car(nome, sistema):
    p = os.path.join(_CAR, nome) if _CAR else ''
    return p if p and os.path.isfile(p) else sistema
F_TIT = _car('Anton-Regular.ttf', '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
F_BLK = _car('Inter-Black.otf', '/usr/share/fonts/opentype/inter/Inter-Black.otf')
F_BOL = _car('Inter-Bold.otf', '/usr/share/fonts/opentype/inter/Inter-Bold.otf')
F_EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
GIORNI = ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica']
GENERE_EMO = {'Serate e club': '🪩', 'Pop e altra musica': '🎤', 'Rock': '🎸', 'Jazz': '🎷', 'Classica': '🎻', 'Teatro': '🎭',
              'Mostre': '🖼️', 'Incontri': '🎙️', 'Cinema': '🎬', 'Sport': '🏀'}
SFONDI = [((255, 46, 99), (124, 58, 237)), ((255, 140, 0), (230, 0, 115)), ((0, 194, 255), (90, 40, 230)),
          ((20, 200, 140), (0, 110, 255)), ((255, 200, 0), (255, 60, 60))]


# ---------------------------------------------------------------- dati
# Le sette città di Events. Lo «slang» è leggero e vero: una parola del posto che i ragazzi usano davvero (cinni a
# Bologna, zio a Milano, bimbi e icché a Firenze, burdèl in Romagna, ghello per i soldi in Emilia-Romagna) e i simboli
# che li fanno sentire a casa (Due Torri, Duomo, Ghirlandina, Castello, biciclette). Niente dialetto stretto né parolacce:
# chi sente un dialetto imitato male lo prende in giro e scorre via; una parola giusta fa dire «parla come noi».
CITTA = {
    'Bologna': dict(cartella='', serate=['CINNI, CHE SI FA', 'STO WEEKEND? 👀'], verde=['POV: NON HAI UN GHELLO', 'MA A BOLOGNA SI ESCE 💸'],
                    tag='TAGGA IL CINNO', tag2='CHE VIENE CON TE', casa='sotto le Due Torri', hash=['bologna', 'cosafareabologna', 'bolognanight', 'unibo']),
    'Milano': dict(cartella='milano', serate=['ZIO, CHE SI FA', 'STO WEEKEND? 👀'], verde=['POV: MILANO COSTA UN BOTTO', 'E TU HAI 0 € 💸'],
                   tag='TAGGA IL SOCIO', tag2='DEL WEEKEND', casa='all\'ombra del Duomo', hash=['milano', 'cosafareamilano', 'milanonight', 'milanogratis']),
    'Firenze': dict(cartella='firenze', serate=['BIMBI, ICCHÉ SI FA', 'STO WEEKEND? 👀'], verde=['POV: TU SE\' AL VERDE', 'MA A FIRENZE SI ESCE 💸'],
                    tag='TAGGA I\' BIMBO', tag2='CHE VIENE CON TE', casa='sotto il Cupolone', hash=['firenze', 'cosafareafirenze', 'firenzenight', 'unifi']),
    'Ravenna': dict(cartella='ravenna', serate=['BURDÈL, CHE SI FA', 'STO WEEKEND? 👀'], verde=['POV: NON HAI UN GHELLO', 'MA VUOI USCIRE 💸'],
                    tag='TAGGA I BURDÈL', tag2='CHE VENGONO CON TE', casa='fra Ravenna, Faenza e Lugo', hash=['ravenna', 'romagna', 'cosafareinromagna', 'faenza']),
    'Ferrara': dict(cartella='ferrara', serate=['FERRARA, CHE SI FA', 'STO WEEKEND? 🚲'], verde=['POV: SEI AL VERDE', 'MA HAI LA BICI 🚲💸'],
                    tag='TAGGA CHI PEDALA', tag2='CON TE', casa='a due pedalate dal Castello', hash=['ferrara', 'cosafareaferrara', 'ferraranight', 'unife']),
    'Modena': dict(cartella='modena', serate=['MODENA, CHE SI FA', 'STO WEEKEND? 👀'], verde=['POV: NON HAI UN GHELLO', 'MA A MODENA SI ESCE 💸'],
                   tag='TAGGA CHI VIENE', tag2='CON TE', casa='sotto la Ghirlandina', hash=['modena', 'cosafareamodena', 'modenanight', 'unimore']),
    'Forlì-Cesena': dict(cartella='forli-cesena', serate=['BURDÈL, CHE SI FA', 'STO WEEKEND? 👀'], verde=['POV: NON HAI UN GHELLO', 'MA VUOI USCIRE 💸'],
                         tag='TAGGA I BURDÈL', tag2='CHE VENGONO CON TE', casa='fra Forlì e Cesena', hash=['forli', 'cesena', 'romagna', 'cosafareinromagna']),
}
CAPOLUOGO = {'Ravenna': 'Ravenna', 'Forlì-Cesena': 'Forlì'}
BIMBI = re.compile(r'bambin|famigli|laboratori|per ragazzi|piccoli|favola|fiaba|dai \d+ anni|0-\d+ anni', re.I)


def leggi(nome, cartella=''):
    t = open(os.path.join(EVENTS, cartella, nome), encoding='utf-8').read()
    d = json.loads(t[t.index('{'):t.rindex('}') + 1])
    return next(v for v in d.values() if isinstance(v, list))


def giorni(dal, al):
    a, b = date.fromisoformat(dal), date.fromisoformat(al)
    return [(a + timedelta(n)).isoformat() for n in range((b - a).days + 1)]


def prossimo_weekend(oggi=None):
    oggi = oggi or date.today()
    ven = oggi + timedelta((4 - oggi.weekday()) % 7)
    return ven.isoformat(), (ven + timedelta(2)).isoformat()


def nel(e, gg, a='data', b='fino'):
    x, y = e.get(a) or '', e.get(b) or e.get(a) or ''
    return bool(x) and any(x <= g <= y for g in gg)


def quando(e, gg):
    """«sab 5 · 21:30» oppure, per chi dura tanto, «ultimi giorni» / «solo sabato» / «tutto il weekend»"""
    x, y = e.get('data') or e.get('inizio'), e.get('fino') or e.get('fine') or e.get('data')
    if x == y:
        d = date.fromisoformat(x)
        ora = (e.get('ora') or '').split('/')[0].strip()
        return f"{GIORNI[d.weekday()][:3]} {d.day}" + (f" · {ora}" if re.match(r'\d', ora) else '')
    if y and y <= gg[-1]:
        return 'ultimi giorni ⏳'
    solo = [g for g in gg if x <= g <= (y or g)]
    if len(solo) == 1:
        d = date.fromisoformat(solo[0]); return f"solo {GIORNI[d.weekday()]} {d.day}"
    return 'tutto il weekend'


def prezzo(e):
    n = e.get('disp_nota') or ''
    m = re.search(r'da\s*([\d.,]+)\s*€', n)
    if m:
        v = float(m.group(1).replace(',', '.'))
        return f"da {v:.0f} €" if v == int(v) else f"da {v:.2f} €".replace('.', ',')
    return ''


def corto(s, n=46):
    s = re.sub(r'\s+', ' ', s or '').strip()
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0] + '…'


def dove(luogo, comune, citta):
    """il luogo, col comune quando non è il capoluogo (in provincia si deve sapere dove andare)"""
    cap = CAPOLUOGO.get(citta, citta)
    return corto(luogo, 34) if not comune or comune == cap else corto(f"{luogo}, {comune}", 40)


def tutti_eventi(citta):
    cart = CITTA[citta]['cartella']
    out = []
    for f in ('serate.js', 'eventi-presto.js', 'eventi.js'):
        try:
            out += leggi(f, cart)
        except (OSError, ValueError, StopIteration):
            pass
    return out


def scegli_serate(citta, gg, quanti=5, seme=0):
    """le serate del weekend per i ragazzi: club e concerti prima, una sera precisa prima di «tutto il weekend»"""
    visti, buoni = set(), []
    for e in tutti_eventi(citta):
        if not nel(e, gg) or e.get('id') in visti:
            continue
        if e.get('genere') not in ('Serate e club', 'Pop e altra musica', 'Rock', 'Jazz', 'Teatro'):
            continue
        if BIMBI.search((e.get('artista') or '') + ' ' + (e.get('descrizione') or '')[:200] + ' ' + (e.get('rassegna') or '')):
            continue            # spettacoli e laboratori per bambini e famiglie: non sono serate per ragazzi
        visti.add(e.get('id')); buoni.append(e)
    caso = random.Random(seme)
    caso.shuffle(buoni)
    peso = {'Serate e club': 0, 'Rock': 1, 'Pop e altra musica': 1, 'Jazz': 2, 'Teatro': 4}
    cap = CAPOLUOGO.get(citta, citta)
    buoni.sort(key=lambda e: (peso.get(e.get('genere'), 5) + (2 if (e.get('fino') or e['data']) > e['data'] else 0)
                              + (3 if 'Candlelight' in (e.get('artista') or '') else 0) + (1 if e.get('citta') != cap else 0)))
    scelti, generi, gio, luoghi = [], {}, {}, set()
    for e in buoni:
        g, d, l = e.get('genere'), e.get('data'), (e.get('luogo') or '').lower()
        if generi.get(g, 0) >= 3 or gio.get(d, 0) >= 3 or l in luoghi:
            continue
        scelti.append(e); generi[g] = generi.get(g, 0) + 1; gio[d] = gio.get(d, 0) + 1; luoghi.add(l)
        if len(scelti) == quanti:
            break
    scelti.reverse()            # conto alla rovescia: la più forte per ultima, è la n.1
    return [dict(n=corto(e.get('artista'), 64), dove=dove(e.get('luogo'), e.get('citta'), citta), quando=quando(e, gg),
                 prezzo=prezzo(e), emo=GENERE_EMO.get(e.get('genere'), '✨'), genere=e.get('genere', '')) for e in scelti]


def scegli_gratis(citta, gg, quanti=5, seme=0):
    """cose gratis del weekend: mostre a ingresso gratuito e incontri a ingresso libero"""
    cart, out = CITTA[citta]['cartella'], []
    try:
        for e in leggi('mostre.js', cart):
            if nel(e, gg, 'inizio', 'fine') and (e.get('ingresso') or '').startswith('gratu'):
                out.append(dict(n=corto(e.get('titolo'), 64), dove=dove(e.get('sede'), e.get('citta'), citta),
                                quando=quando(dict(data=e.get('inizio'), fino=e.get('fine')), gg), prezzo='gratis', emo='🖼️', genere='Mostre'))
    except (OSError, ValueError, StopIteration):
        pass
    try:
        for e in leggi('incontri.js', cart):
            if nel(e, gg) and re.search(r'gratu|ingresso libero|gratis', json.dumps(e, ensure_ascii=False), re.I):
                out.append(dict(n=corto(e.get('artista'), 64), dove=dove(e.get('luogo'), e.get('citta'), citta), quando=quando(e, gg),
                                prezzo='gratis', emo='🎙️', genere='Incontri'))
    except (OSError, ValueError, StopIteration):
        pass
    caso = random.Random(seme); caso.shuffle(out)
    noti = re.compile(r'MAMbo|MAST|Salaborsa|Modernissimo|CUBO|Pepoli|Archiginnasio|Pallavicini|Fava|Triennale|Hangar|Pirelli|Prada|'
                      r'Palazzo Strozzi|Novecento|Castello|Diamanti|MAR\b|Gallerie Estensi|San Domenico|Musei San', re.I)
    out.sort(key=lambda x: (x['genere'] != 'Mostre', not noti.search(x['dove'] + ' ' + x['n'])))
    scelti = out[:quanti]
    scelti.reverse()            # la n.1, l'ultima, è la più forte
    return scelti


def formati(citta, gg, seme=0):
    p = CITTA[citta]
    ven = date.fromisoformat(gg[0]); dom = date.fromisoformat(gg[-1])
    periodo = f"{ven.day}-{dom.day} {mese(dom)}" if ven.month == dom.month else f"{ven.day} {mese(ven)}-{dom.day} {mese(dom)}"
    slug = re.sub(r'[^a-z]+', '-', citta.lower().replace('ì', 'i')).strip('-')
    hashtag = ' '.join('#' + h for h in p['hash'] + ['weekend', 'eventi'])
    serate, gratis = scegli_serate(citta, gg, 5, seme), scegli_gratis(citta, gg, 5, seme)
    out = []
    if len(serate) >= 3:
        out.append(dict(nome=f'{slug}-serate', voci=serate, colore=0, gancio=p['serate'],
                        promessa=[f'{len(serate)} SERATE', 'DA NON PERDERE 🔥'], sotto='resta fino alla n.1 👇',
                        fine=['📌 SALVALO', '👯 ' + p['tag'], p['tag2'], '➕ SEGUI: OGNI GIOVEDÌ', 'IL NUOVO WEEKEND'], url=f'achevents.com/{slug}',
                        anticipo=f'{len(serate)} serate · ven-dom 👇', commento='quale scegli? scrivi il numero 👇',
                        didascalia=f"Cosa fare a {citta} questo weekend ({periodo}) 🔥 {len(serate)} serate {p['casa']}: tu quale scegli? Scrivi il numero nei commenti 👇 "
                                   f"Segui @achevents.com: ogni giovedì il nuovo weekend · programma completo su achevents.com/{slug} {hashtag}"))
    if len(gratis) >= 3:
        out.append(dict(nome=f'{slug}-gratis', voci=gratis, colore=3, gancio=p['verde'],
                        promessa=[f'{len(gratis)} COSE GRATIS', 'QUESTO WEEKEND 🆓'], sotto='zero euro, giuro 👇',
                        fine=['📲 MANDALO', "ALL'AMICO AL VERDE 😅", '📌 SALVALO', '➕ SEGUI: OGNI GIOVEDÌ', 'IL NUOVO WEEKEND'], url=f'achevents.com/{slug}',
                        anticipo=f'{len(gratis)} cose a 0 € · ven-dom 👇', commento='ne conosci altre? scrivile 👇',
                        didascalia=f"Cosa fare gratis a {citta} questo weekend ({periodo}) 🆓 {len(gratis)} cose a zero euro. Ne conosci altre? Scrivile nei commenti 👇 "
                                   f"Segui @achevents.com: ogni giovedì il nuovo weekend · tutto su achevents.com/{slug} {hashtag} #gratis"))
    return out


def mese(d):
    return ['gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'][d.month - 1]


# ---------------------------------------------------------------- disegno
_cache = {}


def font(p, s):
    k = (p, s)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(p, s)
    return _cache[k]


def emoji(ch, alto):
    k = ('emo', ch, alto)
    if k in _cache:
        return _cache[k]
    f = font(F_EMO, 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox() or (0, 0, 1, 1))
    im = im.resize((max(1, int(im.width * alto / im.height)), alto), Image.LANCZOS)
    _cache[k] = im
    return im


EMO_RE = re.compile('[\U0001F100-\U0001F2FF\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u23F3\uFE0F\u200D]+')


def riga(testo, f, colore=(255, 255, 255), bordo=0, ombra=True):
    """una riga di testo con emoji, su sfondo trasparente"""
    pezzi, i = [], 0
    for m in EMO_RE.finditer(testo):
        if m.start() > i:
            pezzi.append(('t', testo[i:m.start()]))
        pezzi.append(('e', m.group(0).replace('️', '')))
        i = m.end()
    if i < len(testo):
        pezzi.append(('t', testo[i:]))
    asc, desc = f.getmetrics(); alto = asc + desc
    larghi = []
    for k, s in pezzi:
        if k == 't':
            larghi.append(int(f.getlength(s)))
        else:
            larghi.append(sum(emoji(ch, int(alto * .78)).width + 6 for ch in s if ch.strip()))
    im = Image.new('RGBA', (sum(larghi) + 2 * bordo + 30, alto + 2 * bordo + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = bordo + 15
    for (k, s), w in zip(pezzi, larghi):
        if k == 't':
            if ombra:
                d.text((x + 6, bordo + 21), s, font=f, fill=(0, 0, 0, 110))
            d.text((x, bordo + 15), s, font=f, fill=colore, stroke_width=bordo, stroke_fill=(0, 0, 0))
        else:
            xx = x
            for ch in s:
                if not ch.strip():
                    continue
                e = emoji(ch, int(alto * .78))
                im.alpha_composite(e, (xx, bordo + 15 + int(alto * .12)))
                xx += e.width + 6
        x += w
    return im


def sfondo(t, c1, c2):
    """sfumatura che si muove piano: la pagina non è mai ferma"""
    g = Image.new('RGB', (1, 256))
    for y in range(256):
        a = .5 + .5 * math.sin(y / 255 * math.pi * 1.2 - math.pi * .6 + .5 * math.sin(t * 1.1))
        g.putpixel((0, y), tuple(int(c1[i] * (1 - a) + c2[i] * a) for i in range(3)))
    return g.resize((W, H), Image.BILINEAR)


def esce(t, t0, dur=.35):
    """0→1 con rimbalzo morbido"""
    x = min(1, max(0, (t - t0) / dur))
    return 1 - (1 - x) ** 3 + .08 * math.sin(x * math.pi) if x < 1 else 1


def incolla(base, im, cx, y, scala=1.0, alfa=1.0, dx=0, larg=960):
    scala = min(scala, larg / im.width) if im.width * scala > larg else scala   # mai fuori dallo schermo
    if scala != 1:
        im = im.resize((max(1, int(im.width * scala)), max(1, int(im.height * scala))), Image.BILINEAR)
    if alfa < 1:
        a = im.getchannel('A').point(lambda v: int(v * alfa)); im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2 + dx), int(y)))


def scheda(v, num, larg=900):
    """il riquadro di una voce: numero grande, nome, quando, dove, prezzo"""
    righe = spezza(v['n'], font(F_BLK, 74), larg - 120)[:3]
    alto = 330 + 92 * len(righe) + 170 + (140 if v.get('prezzo') else 0)
    im = Image.new('RGBA', (larg, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 230, larg - 20, alto - 10), 54, fill=(255, 255, 255, 245))
    n = riga(f'#{num}', font(F_TIT, 250), (255, 230, 0), bordo=10)
    im.alpha_composite(n, (larg // 2 - n.width // 2, -20))
    y = 300
    for s in righe:
        r = riga(s, font(F_BLK, 74), (20, 20, 30), ombra=False)
        im.alpha_composite(r, (larg // 2 - r.width // 2, y)); y += 92
    y += 18
    for s, f, c in ((f"{v['emo']} {v['quando']}", font(F_BOL, 56), (230, 20, 90)), (f"📍 {v['dove']}", font(F_BOL, 46), (60, 60, 80))):
        r = riga(s, f, c, ombra=False)
        if r.width > larg - 60:
            r = r.resize((larg - 60, int(r.height * (larg - 60) / r.width)), Image.LANCZOS)
        im.alpha_composite(r, (larg // 2 - r.width // 2, y)); y += 80
    if v.get('prezzo'):
        p = riga(v['prezzo'].upper(), font(F_TIT, 64), (255, 255, 255), ombra=False)
        bw = p.width + 30
        d.rounded_rectangle((larg // 2 - bw // 2, y + 10, larg // 2 + bw // 2, y + 10 + p.height - 6), 30,
                            fill=(20, 200, 120) if 'GRATIS' in v['prezzo'].upper() else (20, 20, 30))
        im.alpha_composite(p, (larg // 2 - p.width // 2, y + 4))
    return im


def spezza(s, f, larg):
    parole, righe, cur = s.split(), [], ''
    for p in parole:
        prova = (cur + ' ' + p).strip()
        if f.getlength(prova) <= larg:
            cur = prova
        else:
            if cur:
                righe.append(cur)
            cur = p
    if cur:
        righe.append(cur)
    return righe


def video(form, uscita):
    """v2 (30/11 sera, revisione marketing): il primo evento arriva a 2 s (prima 2,9 s), aggancio e promessa insieme,
    schede più grandi al centro dello schermo (non più due terzi vuoti), invito a commentare sotto ogni scheda,
    chiusura con «segui: ogni giovedì il nuovo weekend» e l'indirizzo della città (achevents.com/bologna)."""
    c1, c2 = SFONDI[form['colore'] % len(SFONDI)]
    voci = form['voci']
    T_GAN, T_PRO, T_VOCE, T_FINE = 1.1, 0.9, 2.1, 3.2
    tot = T_GAN + T_PRO + T_VOCE * len(voci) + T_FINE
    gancio = [riga(s, font(F_TIT, 136), bordo=8) for s in form['gancio']]
    anticipo = riga(form.get('anticipo', ''), font(F_BLK, 62), (255, 230, 0), bordo=5)
    promessa = [riga(s, font(F_TIT, 150), (255, 230, 0), bordo=9) for s in form['promessa']]
    sotto = riga(form['sotto'], font(F_BLK, 58), bordo=4)
    schede = [scheda(v, len(voci) - i) for i, v in enumerate(voci)]
    commento = riga(form.get('commento', ''), font(F_BLK, 54), bordo=4)
    fine = [riga(s, font(F_TIT, 106), (255, 255, 255) if i % 2 else (255, 230, 0), bordo=8) for i, s in enumerate(form['fine'])]
    url = form.get('url', 'achevents.com')
    marchio = riga(url, font(F_BLK, 56), bordo=4)
    u = riga(url, font(F_TIT, 92), (20, 20, 30), ombra=False)
    pill = Image.new('RGBA', (u.width + 90, u.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), 46, fill=(255, 230, 0, 255))
    pill.alpha_composite(u, (45, 14))
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                              '-movflags', '+faststart', uscita], stdin=subprocess.PIPE)
        for k in range(int(tot * FPS)):
            t = k / FPS
            fr = sfondo(t, c1, c2).convert('RGBA')
            # barra di avanzamento: dice «manca poco», si resta
            ImageDraw.Draw(fr).rounded_rectangle((60, 200, 60 + int((W - 120) * t / tot), 216), 8, fill=(255, 255, 255, 230))
            if t < T_GAN:                                     # aggancio + anticipo del valore: chi scorre capisce in 1 s
                tremo = 10 * math.sin(t * 40) * max(0, 1 - t * 3)
                for i, g in enumerate(gancio):
                    incolla(fr, g, W / 2, 700 + i * 180, scala=esce(t, i * .1, .25), dx=tremo)
                incolla(fr, anticipo, W / 2, 1100, alfa=min(1, max(0, (t - .25) / .2)))
            elif t < T_GAN + T_PRO:                           # promessa + curiosità aperta
                tt = t - T_GAN
                for i, g in enumerate(promessa):
                    incolla(fr, g, W / 2, 640 + i * 190, scala=esce(tt, i * .08, .25))
                incolla(fr, sotto, W / 2, 1080, alfa=min(1, max(0, (tt - .2) / .2)))
            elif t < tot - T_FINE:                            # le voci, dalla n.5 alla n.1, grandi e al centro
                tt = t - T_GAN - T_PRO
                i = min(int(tt // T_VOCE), len(schede) - 1); x = tt - i * T_VOCE
                dx = (1 - esce(x, 0, .25)) * W if x < .27 else (0 if x < T_VOCE - .16 else -(x - (T_VOCE - .16)) / .16 * W)
                sc = schede[i]
                incolla(fr, sc, W / 2, max(300, 860 - sc.height * 1.06 / 2), scala=1.06, dx=dx)
                incolla(fr, commento, W / 2, 1330, alfa=.95)
                incolla(fr, marchio, W / 2, 1430, alfa=.9)
            else:                                             # chiusura: salva, tagga, segui, indirizzo; poi si riparte
                tt = t - (tot - T_FINE)
                for i, g in enumerate(fine):
                    incolla(fr, g, W / 2, 330 + i * 150, scala=esce(tt, i * .12, .25))
                incolla(fr, pill, W / 2, 1150, scala=esce(tt, .6, .3))
            p.stdin.write(fr.convert('RGB').tobytes())
        p.stdin.close()
        p.wait()
    return round(tot, 1)


def main(argv):
    if not argv or argv[0].startswith('-'):
        print(__doc__); return 2
    cart = argv[0]; os.makedirs(cart, exist_ok=True)
    citta = [argv[argv.index('--citta') + 1]] if '--citta' in argv else list(CITTA)
    dal, al = prossimo_weekend()
    if '--dal' in argv:
        dal, al = argv[argv.index('--dal') + 1], argv[argv.index('--al') + 1]
    gg = giorni(dal, al)
    testi = []
    for c in citta:
        for form in formati(c, gg):
            f = os.path.join(cart, form['nome'] + '.mp4')
            durata = video(form, f)
            testi.append(f"▶ {form['nome']}.mp4 ({durata} s)\n{form['didascalia']}\n")
            print(f, durata, 's,', len(form['voci']), 'voci')
    open(os.path.join(cart, 'didascalie.txt'), 'w', encoding='utf-8').write('\n'.join(testi))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
