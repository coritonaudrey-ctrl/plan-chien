#!/usr/bin/env python3
"""Récupère les titres de la semaine de chaque média via Google News (RSS)
et écrit kiosque-papa/news.json, lu par index.html.

Usage : python3 kiosque-papa/fetch_news.py
"""
import base64, json, os, re, sys, time, urllib.parse, urllib.request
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
# requête plus précise pour certains médias (ex. Mediapart : le journal, sans les blogs ni l'AFP)
SITE_PATH = {"Mediapart": "mediapart.fr/journal"}
BLAST_YT = "UC__xRB5L4toU9yYawt_lIKg"  # chaîne YouTube « BLAST, Le souffle de l'info »
PER_MEDIA = 6
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "news.json")


def get(url, tries=6):
    """Télécharge une URL, en réessayant (le flux YouTube répond souvent 503)."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 + 2 * i)


def gnews(query, domain):
    q = urllib.parse.quote(query)
    root = ET.fromstring(get(f"https://news.google.com/rss/search?q={q}&hl=fr&gl=FR&ceid=FR:fr"))
    items = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        srcel = it.find("source")
        src = (srcel.text or "").strip() if srcel is not None else ""
        srcurl = srcel.get("url", "") if srcel is not None else ""
        if srcurl and domain not in srcurl:
            continue  # article d'un autre média
        if src and title.endswith(" - " + src):
            title = title[: -len(" - " + src)]
        try:
            d = parsedate_to_datetime(it.findtext("pubDate")).astimezone(timezone.utc).isoformat()
        except Exception:
            d = ""
        if title and link.startswith("https://"):
            items.append({"t": re.sub(r"\s+", " ", title), "u": link, "d": d})
    items.sort(key=lambda x: x["d"], reverse=True)
    return items


def fetch(name, domain):
    items = gnews(f"site:{SITE_PATH.get(name, domain)} when:7d", domain)
    if len(items) < 2:  # repli : recherche par nom, filtrée sur le domaine du média
        items = gnews(f'"{name}" when:30d', domain) or items
    return items[:PER_MEDIA]


def blast_videos(n=3):
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    root = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={BLAST_YT}"))
    out = []
    for e in root.findall("a:entry", ns):
        vid = e.findtext("yt:videoId", namespaces=ns)
        t = (e.findtext("a:title", namespaces=ns) or "").strip()
        d = e.findtext("a:published", namespaces=ns) or ""
        if not vid or not t:
            continue
        if len(out) >= n:
            break
        try:
            img = "data:image/jpeg;base64," + base64.b64encode(get(f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg")).decode()
        except Exception:
            img = ""
        out.append({"t": t, "u": f"https://www.youtube.com/watch?v={vid}", "d": d, "img": img})
    return out


def main():
    data, ok = {}, 0
    for name, dom in MEDIAS.items():
        try:
            data[name] = fetch(name, dom)
            ok += bool(data[name])
            print(f"{name}: {len(data[name])}")
        except Exception as e:
            data[name] = []
            print(f"{name}: ERREUR {e}", file=sys.stderr)
        time.sleep(0.5)
    try:
        videos = blast_videos()
        print(f"Vidéos Blast : {len(videos)}")
    except Exception as e:
        videos = []
        print(f"Vidéos Blast : ERREUR {e}", file=sys.stderr)
    if ok < 5:
        sys.exit(f"Seulement {ok} médias avec des titres : news.json non modifié.")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"maj": datetime.now(timezone.utc).isoformat(), "videos": videos, "medias": data}, f, ensure_ascii=False, indent=0)
    print(f"OK : {ok}/{len(MEDIAS)} médias -> {OUT}")


if __name__ == "__main__":
    main()
