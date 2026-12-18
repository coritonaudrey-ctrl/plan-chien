#!/usr/bin/env python3
"""Récupère les titres de la semaine de chaque média via Google News (RSS)
et écrit kiosque-papa/news.json, lu par index.html.

Usage : python3 kiosque-papa/fetch_news.py
"""
import json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

# nom affiché (identique à index.html) -> domaine du site
MEDIAS = {
    "Blast": "blast-info.fr", "Le Média": "lemediatv.fr", "Hors-Série": "hors-serie.net",
    "Mediapart": "mediapart.fr", "Off Investigation": "off-investigation.fr",
    "Arrêt sur images": "arretsurimages.net", "Acrimed": "acrimed.org", "StreetPress": "streetpress.com",
    "L'Humanité": "humanite.fr", "Libération": "liberation.fr", "Politis": "politis.fr",
    "Alternatives Économiques": "alternatives-economiques.fr",
    "Le Monde diplomatique": "monde-diplomatique.fr", "Regards": "regards.fr", "Le Vent Se Lève": "lvsl.fr",
    "Frustration": "frustrationmagazine.fr", "Socialter": "socialter.fr", "Fakir": "fakirpresse.info",
    "Reporterre": "reporterre.net", "Basta!": "basta.media", "Rapports de force": "rapportsdeforce.fr",
    "Mr Mondialisation": "mrmondialisation.org", "Révolution Permanente": "revolutionpermanente.fr",
    "Lundimatin": "lundi.am", "Contretemps": "contretemps.eu", "L'Anticapitaliste": "lanticapitaliste.org",
    "Lutte Ouvrière": "lutte-ouvriere.org",
}
PER_MEDIA = 6
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "news.json")


def fetch(domain):
    q = urllib.parse.quote(f"site:{domain} when:7d")
    url = f"https://news.google.com/rss/search?q={q}&hl=fr&gl=FR&ceid=FR:fr"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (kiosque)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    items = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        src = (it.findtext("source") or "").strip()
        if src and title.endswith(" - " + src):
            title = title[: -len(" - " + src)]
        try:
            d = parsedate_to_datetime(it.findtext("pubDate")).astimezone(timezone.utc).isoformat()
        except Exception:
            d = ""
        if title and link.startswith("https://"):
            items.append({"t": re.sub(r"\s+", " ", title), "u": link, "d": d})
    items.sort(key=lambda x: x["d"], reverse=True)
    return items[:PER_MEDIA]


def main():
    data, ok = {}, 0
    for name, dom in MEDIAS.items():
        try:
            data[name] = fetch(dom)
            ok += bool(data[name])
            print(f"{name}: {len(data[name])}")
        except Exception as e:
            data[name] = []
            print(f"{name}: ERREUR {e}", file=sys.stderr)
        time.sleep(0.5)
    if ok < 5:
        sys.exit(f"Seulement {ok} médias avec des titres : news.json non modifié.")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"maj": datetime.now(timezone.utc).isoformat(), "medias": data}, f, ensure_ascii=False, indent=0)
    print(f"OK : {ok}/{len(MEDIAS)} médias -> {OUT}")


if __name__ == "__main__":
    main()
