#!/bin/bash
# Elenco delle estensioni di Chrome del Mac di casa (5/12/2026), in sola lettura, per decidere quali togliere.
# Legge i manifest nella cartella del profilo e mette l'elenco su http://localhost:8766 per 20 minuti.
#   curl -fsSL https://raw.githubusercontent.com/drdonatistefano-cmyk/ach-officina/main/mac/estensioni.sh | bash
DIR="$HOME/Library/Application Support/ach/estensioni"; mkdir -p "$DIR"
PY=/usr/bin/python; command -v python3 >/dev/null 2>&1 && PY=python3
"$PY" - "$HOME/Library/Application Support/Google/Chrome" "$DIR/index.html" <<'PYEOF'
import io, json, os, sys, glob
base, out = sys.argv[1], sys.argv[2]
righe = []
for prof in sorted(glob.glob(os.path.join(base, "*", "Extensions"))):
    nome_prof = os.path.basename(os.path.dirname(prof))
    for ext in sorted(os.listdir(prof)):
        vers = sorted(glob.glob(os.path.join(prof, ext, "*", "manifest.json")))
        if not vers: continue
        try:
            m = json.load(io.open(vers[-1], encoding="utf-8-sig"))
        except Exception:
            continue
        def msg(v):
            if isinstance(v, basestring if sys.version_info[0] == 2 else str) and v.startswith("__MSG_"):
                chiave = v[6:-2].lower()
                d = os.path.dirname(vers[-1])
                for lingua in ("it", "en", "en_US", m.get("default_locale", "en")):
                    f = os.path.join(d, "_locales", lingua, "messages.json")
                    if os.path.exists(f):
                        try:
                            mm = json.load(io.open(f, encoding="utf-8-sig"))
                            for k, val in mm.items():
                                if k.lower() == chiave: return val.get("message", v)
                        except Exception: pass
            return v
        nome = msg(m.get("name", "?")); desc = msg(m.get("description", ""))
        if ext in ("nmmhkkegccagdldgiimedpiccmgmieda", "pkedcjkdefgpdelpbcmbmeomcjbeemfm", "ghbmnnjooekpmoecnnnilnnbdlolhkhi"):
            continue  # componenti interni di Chrome (pagamenti, Cast, Documenti offline)
        righe.append((nome_prof, nome, m.get("version", ""), ext, desc))
html = [u"<!doctype html><meta charset=utf-8><title>Estensioni Chrome</title><h1>Estensioni di Chrome: %d</h1><table border=1 cellpadding=4>" % len(righe),
        u"<tr><th>profilo</th><th>nome</th><th>versione</th><th>id</th><th>descrizione</th></tr>"]
for r in righe:
    html.append(u"<tr>" + u"".join(u"<td>%s</td>" % (u"%s" % x).replace(u"<", u"&lt;")[:200] for x in r) + u"</tr>")
io.open(out, "w", encoding="utf-8").write(u"\n".join(html) + u"</table>")
print("estensioni trovate: %d" % len(righe))
PYEOF
cd "$DIR" || exit 1
if command -v python3 >/dev/null 2>&1; then nohup python3 -m http.server 8766 --bind 127.0.0.1 >/dev/null 2>&1 &
else nohup /usr/bin/python -c 'import BaseHTTPServer,SimpleHTTPServer; BaseHTTPServer.HTTPServer(("127.0.0.1",8766),SimpleHTTPServer.SimpleHTTPRequestHandler).serve_forever()' >/dev/null 2>&1 &
fi
PID=$!; nohup bash -c "sleep 1200; kill $PID" >/dev/null 2>&1 &
echo "Fatto. Elenco su http://localhost:8766 per 20 minuti."
