import json
from pathlib import Path

TRANSLATIONS = {
    "en": {
        "name": "Boujdour",
        "tag": "Atlantic Coast",
        "desc": "Atlantic waves, cape lighthouse, and desert horizon",
    },
    "fr": {
        "name": "Boujdour",
        "tag": "Côte atlantique",
        "desc": "Vagues de l'Atlantique, phare du cap et horizon saharien",
    },
    "es": {
        "name": "Boujdour",
        "tag": "Costa atlántica",
        "desc": "Oleaje atlántico, faro del cabo y horizonte del desierto",
    },
    "ar": {
        "name": "بوجدور",
        "tag": "الساحل الأطلسي",
        "desc": "أمواج الأطلسي ومنارة الرأس وأفق الصحراء",
    },
}

for base in [Path("js/translations"), Path("translations")]:
    if not base.exists():
        continue
    for lang, fields in TRANSLATIONS.items():
        f = base / lang / "destinations_page.json"
        if not f.exists():
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        for attr, val in fields.items():
            data[f"cities.boujdour.{attr}"] = val
            data[f"destinations_page.cities.boujdour.{attr}"] = val
        if "_cities" in data and isinstance(data["_cities"], dict):
            data["_cities"]["boujdour"] = fields
        f.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print("OK i18n :", f)
