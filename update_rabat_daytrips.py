import json
import re
from pathlib import Path

# 1. Localiser la page HTML contenant "Day trips from Rabat"
target_html = None
for p in sorted(Path(".").glob("*.html")):
    txt = p.read_text(encoding="utf-8", errors="ignore")
    if "Day trips from Rabat" in txt or "daytrips" in txt.lower():
        target_html = p
        break

if not target_html and Path("rabat.html").exists():
    target_html = Path("rabat.html")

if not target_html:
    print("[!] Aucun fichier HTML contenant 'Day trips from Rabat' trouvé.")
    raise SystemExit(1)

print(f"Page cible détectée : {target_html}")
html = target_html.read_text(encoding="utf-8")

# Trouver une image locale valide pour Salé et Kénitra si présente dans images/
def find_img(keywords, fallback):
    img_root = Path("images")
    if img_root.exists():
        for ext in ("*.webp", "*.jpg", "*.jpeg", "*.png"):
            for f in sorted(img_root.rglob(ext)):
                name = f.name.lower()
                if any(k in name for k in keywords) and f.stat().st_size > 0:
                    return str(f).replace("\\", "/")
    return fallback

sale_img = find_img(["sale", "salé"], "images/home/city-rabat.webp")
kenitra_img = find_img(["kenitra", "kénitra", "mehdiya"], "images/home/city-rabat.webp")

SALE_DATA = {
    "slug": "sale",
    "href": "sale.html",
    "img": sale_img,
    "en": {
        "title": "Salé",
        "desc": "Historic twin city across the Bouregreg river — medina, Bab Lamrissa and quiet coastal walks.",
    },
    "fr": {
        "title": "Salé",
        "desc": "Ville jumelle historique de l'autre côté du Bouregreg — médina, Bab Lamrissa et balades côtières.",
    },
    "es": {
        "title": "Salé",
        "desc": "Ciudad histórica al otro lado del río Bouregreg — medina, Bab Lamrissa y paseos costeros.",
    },
    "ar": {
        "title": "سلا",
        "desc": "المدينة التاريخية على الضفة المقابلة لأبي رقراق — المدينة العتيقة وباب المريسة ومسارات ساحلية هادئة.",
    },
}

KENITRA_DATA = {
    "slug": "kenitra",
    "href": "kenitra.html",
    "img": kenitra_img,
    "en": {
        "title": "Kénitra",
        "desc": "Quick northern rail hop — Sebou riverfront, Maâmora forest edges and nearby Mehdiya beach.",
    },
    "fr": {
        "title": "Kénitra",
        "desc": "Accès rapide en train vers le nord — rives du Sebou, lisière de la Maâmora et plage de Mehdiya.",
    },
    "es": {
        "title": "Kenitra",
        "desc": "Conexión rápida en tren hacia el norte — ribera del Sebú, bordes de la Maâmora y playa de Mehdía.",
    },
    "ar": {
        "title": "القنيطرة",
        "desc": "رحلة سريعة بالقطار شمالاً — ضفاف سبو وأطراف غابة المعمورة وشاطئ المهدية القريب.",
    },
}

# 2. Mettre à jour les fichiers JSON dans js/translations/{en,fr,es,ar}/
updated_jsons = 0
for lang in ("en", "fr", "es", "ar"):
    lang_dir = Path("js/translations") / lang
    if not lang_dir.exists():
        continue
    for jpath in sorted(lang_dir.glob("*.json")):
        raw_txt = jpath.read_text(encoding="utf-8")
        if not any(w in raw_txt.lower() for w in ("rabat", "day_trips", "daytrips", "larache", "marrakech")):
            continue
        data = json.loads(raw_txt)
        changed = False

        def walk_replace(obj):
            nonlocal changed
            if isinstance(obj, dict):
                # Remplacer des entrées nommées marrakech / larache dans des dicts de daytrips
                keys_to_check = list(obj.keys())
                for k in keys_to_check:
                    kl = k.lower()
                    val = obj[k]
                    if kl in ("larache",) and isinstance(val, dict):
                        obj["sale"] = {
                            **val,
                            "title": SALE_DATA[lang]["title"],
                            "name": SALE_DATA[lang]["title"],
                            "desc": SALE_DATA[lang]["desc"],
                            "description": SALE_DATA[lang]["desc"],
                            "href": SALE_DATA[lang]["href"],
                            "url": SALE_DATA[lang]["href"],
                        }
                        del obj[k]
                        changed = True
                    elif kl in ("marrakech",) and isinstance(val, dict):
                        obj["kenitra"] = {
                            **val,
                            "title": KENITRA_DATA[lang]["title"],
                            "name": KENITRA_DATA[lang]["title"],
                            "desc": KENITRA_DATA[lang]["desc"],
                            "description": KENITRA_DATA[lang]["desc"],
                            "href": KENITRA_DATA[lang]["href"],
                            "url": KENITRA_DATA[lang]["href"],
                        }
                        del obj[k]
                        changed = True
                    else:
                        walk_replace(val)
            elif isinstance(obj, list):
                for item in obj:
                    if isinstance(item, dict):
                        text_blob = " ".join(str(v).lower() for v in item.values() if isinstance(v, (str, int, float)))
                        if "larache" in text_blob and "rabat" not in text_blob:
                            for tk in ("title", "name", "city"):
                                if tk in item and isinstance(item[tk], str):
                                    item[tk] = SALE_DATA[lang]["title"]
                            for dk in ("desc", "description", "subtitle", "text"):
                                if dk in item and isinstance(item[dk], str):
                                    item[dk] = SALE_DATA[lang]["desc"]
                            for hk in ("href", "url", "link"):
                                if hk in item and isinstance(item[hk], str):
                                    item[hk] = SALE_DATA[lang]["href"]
                            changed = True
                        elif "marrakech" in text_blob and "rabat" not in text_blob:
                            for tk in ("title", "name", "city"):
                                if tk in item and isinstance(item[tk], str):
                                    item[tk] = KENITRA_DATA[lang]["title"]
                            for dk in ("desc", "description", "subtitle", "text"):
                                if dk in item and isinstance(item[dk], str):
                                    item[dk] = KENITRA_DATA[lang]["desc"]
                            for hk in ("href", "url", "link"):
                                if hk in item and isinstance(item[hk], str):
                                    item[hk] = KENITRA_DATA[lang]["href"]
                            changed = True
                    walk_replace(item)

        walk_replace(data)
        if changed:
            jpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            updated_jsons += 1
            print(f"[{lang}] Mis à jour : {jpath}")

print(f"Total fichiers JSON mis à jour : {updated_jsons}")

# 3. Mettre à jour la section Day trips from Rabat dans le HTML
sec_pattern = re.compile(r'(<section\b[^>]*>[\s\S]*?Day trips from Rabat[\s\S]*?</section>)', re.IGNORECASE)
m = sec_pattern.search(html)
if m:
    sec = m.group(1)
    # Remplacer les cartes ou occurrences Larache et Marrakech à l'intérieur de cette section
    sec = re.sub(r'href="[^"]*larache[^"]*"', f'href="{SALE_DATA["href"]}"', sec, flags=re.IGNORECASE)
    sec = re.sub(r'href="[^"]*marrakech[^"]*"', f'href="{KENITRA_DATA["href"]}"', sec, flags=re.IGNORECASE)
    sec = sec.replace("Larache", SALE_DATA["en"]["title"]).replace("Marrakech", KENITRA_DATA["en"]["title"])
    sec = sec.replace(
        "Coastal town at the Loukkos river mouth north along the Atlantic road.",
        SALE_DATA["en"]["desc"],
    )
    sec = re.sub(
        r"Imperial southern city with medina[^<]*",
        KENITRA_DATA["en"]["desc"],
        sec,
    )
    html = html[:m.start(1)] + sec + html[m.end(1):]
    target_html.write_text(html, encoding="utf-8")
    print(f"OK: section 'Day trips from Rabat' mise à jour dans {target_html}.")
else:
    print("[!] Bloc <section> contenant 'Day trips from Rabat' non trouvé directement.")
