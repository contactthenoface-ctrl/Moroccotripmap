import json
from pathlib import Path

TRANSLATIONS = {
    "en": {
        "kenitra": {
            "name": "Kenitra",
            "tag": "Atlantic Coast",
            "desc": "Mehdiya beaches, Sebou river, and Sidi Boughaba reserve",
        },
        "sale": {
            "name": "Sale",
            "tag": "Atlantic Coast",
            "desc": "Historic medina, crafts, and Bouregreg waterfront",
        },
    },
    "fr": {
        "kenitra": {
            "name": "Kénitra",
            "tag": "Côte atlantique",
            "desc": "Plages de Mehdiya, Sebou et réserve de Sidi Boughaba",
        },
        "sale": {
            "name": "Salé",
            "tag": "Côte atlantique",
            "desc": "Médina historique, artisanat et rives du Bouregreg",
        },
    },
    "es": {
        "kenitra": {
            "name": "Kenitra",
            "tag": "Costa atlántica",
            "desc": "Playas de Mehdía, río Sebú y reserva de Sidi Boughaba",
        },
        "sale": {
            "name": "Salé",
            "tag": "Costa atlántica",
            "desc": "Medina histórica, artesanía y ribera del Bu Regreg",
        },
    },
    "ar": {
        "kenitra": {
            "name": "القنيطرة",
            "tag": "الساحل الأطلسي",
            "desc": "شواطئ المهدية ونهر سبو ومحمية سيدي بوغابة",
        },
        "sale": {
            "name": "سلا",
            "tag": "الساحل الأطلسي",
            "desc": "المدينة العتيقة والصناعة التقليدية وضفاف أبي رقراق",
        },
    },
}

# Adaptez le chemin si votre dossier translations est ailleurs (ex: js/translations ou translations)
bases = [Path("js/translations"), Path("translations")]

for base in bases:
    if not base.exists():
        continue
    for lang, cities in TRANSLATIONS.items():
        file_path = base / lang / "destinations_page.json"
        if not file_path.exists():
            continue
        data = json.loads(file_path.read_text(encoding="utf-8"))
        for city_key, fields in cities.items():
            for attr, val in fields.items():
                data[f"cities.{city_key}.{attr}"] = val
            if "_cities" in data and isinstance(data["_cities"], dict):
                data["_cities"][city_key] = fields
        file_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Mis à jour : {file_path}")
