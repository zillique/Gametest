#!/usr/bin/env python3
"""Refait index.html à partir de catalogue.json et contrôle le dépôt. Usage : python3 outils/accueil.py"""
import json, os, re, sys, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
Mo = 1048576; erreurs = []; blocs = ""; vus = set(); e = html.escape
for s in json.load(open("catalogue.json", encoding="utf8")):
    cartes = ""
    for p in s["pages"]:
        d = p["dossier"]; vus.add(d)
        for f in ("index.html", "apercu.jpg"):
            if not os.path.isfile(f"{d}/{f}"): erreurs.append(f"manque {d}/{f}")
        page = f"{d}/index.html"; t = os.path.getsize(page) / Mo if os.path.isfile(page) else 0
        cartes += f'<a href="{d}/"><img src="{d}/apercu.jpg" alt=""><b>{e(p["nom"])}</b><span>{e(p["moteur"])}, {t:.1f} Mo</span></a>'.replace(f"{t:.1f} Mo", f"{t:.1f}".replace(".", ",") + " Mo")
    c = s.get("credits")
    if not c or not os.path.isfile(c): erreurs.append("crédits absents : " + s["titre"])
    blocs += f'<h2>{e(s["titre"])}</h2><p>{e(s["texte"])}</p><div class="g">{cartes}</div><p><a href="{c}">Crédits et licences</a></p>'
for n in sorted(os.listdir(".")):  # un dossier par page, à la racine : le lien reste court
    if os.path.isdir(n) and n[0] != "." and n not in ("outils", "sources", "jeux", "scenes") and n not in vus: erreurs.append(f"{n} absent de catalogue.json")
for rayon in ("jeux", "scenes"):  # anciennes adresses : seulement des renvois vers un dossier qui existe
    for n in sorted(os.listdir(rayon)):
        f = f"{rayon}/{n}/index.html"
        if not os.path.isdir(f"{rayon}/{n}"): continue
        m = re.search(r'replace\("\.\./\.\./([^/"]+)/"', open(f, encoding="utf8").read()) if os.path.isfile(f) and os.path.getsize(f) < 5000 else None
        if not m or not os.path.isfile(m[1] + "/index.html"): erreurs.append(f"{rayon}/{n} : ancienne adresse sans renvoi valable")
total = 0
for d, ds, fs in os.walk("."):
    if ".git" in ds: ds.remove(".git")
    for f in fs:
        t = os.path.getsize(os.path.join(d, f)); total += t
        if t > 50 * Mo: erreurs.append(f"fichier de plus de 50 Mo : {d}/{f}")
if total > 900 * Mo: erreurs.append("dépôt de plus de 900 Mo")
print(f"total {total/Mo:.0f} Mo")
if erreurs: print("REFUSÉ\n" + "\n".join(erreurs)); sys.exit(1)
open("index.html", "w", encoding="utf8").write(f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Jeux et scènes 3D à essayer</title>
<style>body{{margin:0;padding:20px;font:18px/1.4 system-ui,sans-serif;background:#14181f;color:#f3f1ec}}main{{max-width:1100px;margin:auto}}h1{{font-size:28px}}h2{{font-size:22px;margin-top:32px}}.g{{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}}a{{color:inherit}}.g a{{display:block;background:#222936;border-radius:14px;overflow:hidden;text-decoration:none;padding-bottom:14px}}img{{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}}b,span{{display:block;padding:8px 14px 0}}span{{color:#b9c0cc;font-size:16px;padding-top:2px}}</style></head>
<body><main><h1>Jeux et scènes 3D à essayer</h1>{blocs}</main></body></html>''')
print("OK")
