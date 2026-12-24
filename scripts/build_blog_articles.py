import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "/Moroccotripmap"
LANGS = ("fr", "en", "es", "ar")

UI_LABELS = {
    "fr": {
        "blog": "Blog",
        "back": "← Retour au blog",
        "city_guide": "Voir le guide de la ville →",
        "cities": {
            "agadir": "Agadir",
            "marrakech": "Marrakech",
            "fes": "Fès",
            "casablanca": "Casablanca",
            "chefchaouen": "Chefchaouen",
            "tanger": "Tanger",
        },
        "tags": {
            "gastronomie": "Gastronomie",
            "guides": "Guides de voyage",
            "itineraires": "Itinéraires",
            "culture": "Culture & patrimoine",
        },
    },
    "en": {
        "blog": "Blog",
        "back": "← Back to blog",
        "city_guide": "View city guide →",
        "cities": {
            "agadir": "Agadir",
            "marrakech": "Marrakech",
            "fes": "Fes",
            "casablanca": "Casablanca",
            "chefchaouen": "Chefchaouen",
            "tanger": "Tangier",
        },
        "tags": {
            "gastronomie": "Gastronomy",
            "guides": "Travel Guides",
            "itineraires": "Itineraries",
            "culture": "Culture & Heritage",
        },
    },
    "es": {
        "blog": "Blog",
        "back": "← Volver al blog",
        "city_guide": "Ver guía de la ciudad →",
        "cities": {
            "agadir": "Agadir",
            "marrakech": "Marrakech",
            "fes": "Fez",
            "casablanca": "Casablanca",
            "chefchaouen": "Chefchaouen",
            "tanger": "Tánger",
        },
        "tags": {
            "gastronomie": "Gastronomía",
            "guides": "Guías de viaje",
            "itineraires": "Itinerarios",
            "culture": "Cultura y patrimonio",
        },
    },
    "ar": {
        "blog": "المدونة",
        "back": "العودة إلى المدونة →",
        "city_guide": "← دليل المدينة",
        "cities": {
            "agadir": "أكادير",
            "marrakech": "مراكش",
            "fes": "فاس",
            "casablanca": "الدار البيضاء",
            "chefchaouen": "شفشاون",
            "tanger": "طنجة",
        },
        "tags": {
            "gastronomie": "المطبخ المغربي",
            "guides": "أدلة السفر",
            "itineraires": "برامج الرحلات",
            "culture": "الثقافة والتراث",
        },
    },
}


def extract_shell(index_path: Path):
    html = index_path.read_text(encoding="utf-8")
    header_m = re.search(r"(<header\b.*?</header>)", html, flags=re.S)
    footer_m = re.search(r"(<footer\b.*?</footer>)", html, flags=re.S)
    header = header_m.group(1) if header_m else ""
    footer = footer_m.group(1) if footer_m else ""
    return header, footer


def localize_shell_links(block: str, prefix: str, lang: str) -> str:
    block = re.sub(r'href="(?:\.\./)+', f'href="{prefix}/', block)
    block = re.sub(
        r'href="(?:/Moroccotripmap)?/?(?:fr|en|es|ar)?/?blog(?:/index\.html|/)?"',
        f'href="{prefix}/{lang}/blog/"',
        block,
    )
    return block


def build():
    template = (ROOT / "templates/blog_article.html").read_text(encoding="utf-8")
    articles = json.loads((ROOT / "data/blog_articles.json").read_text(encoding="utf-8"))

    ref_index = ROOT / "fr/blog/index.html"
    if not ref_index.exists():
        ref_index = ROOT / "blog/index.html"
    header_raw, footer_raw = extract_shell(ref_index)

    count = 0
    for art in articles:
        slug = art["slug"]
        city_key = art.get("city_key", "")
        city_page = art.get("city_page", "destinations.html")
        date = art.get("date", "")
        hero = art.get("hero", f"{BASE_URL}/images/logo.webp")
        tags = art.get("tags", [])
        translations = art.get("translations", {})

        # Pages localisées {lang}/blog/{slug}.html
        for lang in LANGS:
            tr = translations.get(lang) or translations.get("en") or next(iter(translations.values()))
            labels = UI_LABELS[lang]
            prefix = "../.."
            header_html = localize_shell_links(header_raw, prefix, lang)
            footer_html = localize_shell_links(footer_raw, prefix, lang)

            badges = "".join(
                f'<span class="px-2.5 py-0.5 rounded-full bg-creme/15 text-creme font-medium">{labels["tags"].get(t, t)}</span>'
                for t in tags
            )

            out = template
            replacements = {
                "{{LANG}}": lang,
                "{{DIR}}": "rtl" if lang == "ar" else "ltr",
                "{{TITLE}}": tr["title"],
                "{{EXCERPT}}": tr["excerpt"],
                "{{SLUG}}": slug,
                "{{BASE_URL}}": BASE_URL,
                "{{PREFIX}}": prefix,
                "{{CANONICAL_URL}}": f"{BASE_URL}/{lang}/blog/{slug}.html",
                "{{HERO_URL}}": hero,
                "{{BLOG_INDEX_HREF}}": f"{prefix}/{lang}/blog/",
                "{{BLOG_LABEL}}": labels["blog"],
                "{{CITY_LABEL}}": labels["cities"].get(city_key, city_key),
                "{{DATE}}": date,
                "{{READ_TIME}}": tr.get("read_time", ""),
                "{{TAGS_BADGES_HTML}}": badges,
                "{{BODY_HTML}}": tr["body_html"],
                "{{BACK_TO_BLOG_LABEL}}": labels["back"],
                "{{CITY_GUIDE_HREF}}": f"{prefix}/{city_page}",
                "{{CITY_GUIDE_LABEL}}": labels["city_guide"],
                "{{HEADER_HTML}}": header_html,
                "{{FOOTER_HTML}}": footer_html,
            }
            for k, v in replacements.items():
                out = out.replace(k, v)

            dest = ROOT / lang / "blog" / f"{slug}.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(out, encoding="utf-8")
            count += 1

        # Fallback racine blog/{slug}.html en EN
        tr_en = translations.get("en") or next(iter(translations.values()))
        labels_en = UI_LABELS["en"]
        prefix_root = ".."
        header_root = localize_shell_links(header_raw, prefix_root, "en")
        footer_root = localize_shell_links(footer_raw, prefix_root, "en")
        badges_en = "".join(
            f'<span class="px-2.5 py-0.5 rounded-full bg-creme/15 text-creme font-medium">{labels_en["tags"].get(t, t)}</span>'
            for t in tags
        )
        out_root = template
        for k, v in {
            "{{LANG}}": "en",
            "{{DIR}}": "ltr",
            "{{TITLE}}": tr_en["title"],
            "{{EXCERPT}}": tr_en["excerpt"],
            "{{SLUG}}": slug,
            "{{BASE_URL}}": BASE_URL,
            "{{PREFIX}}": prefix_root,
            "{{CANONICAL_URL}}": f"{BASE_URL}/blog/{slug}.html",
            "{{HERO_URL}}": hero,
            "{{BLOG_INDEX_HREF}}": f"{prefix_root}/en/blog/",
            "{{BLOG_LABEL}}": labels_en["blog"],
            "{{CITY_LABEL}}": labels_en["cities"].get(city_key, city_key),
            "{{DATE}}": date,
            "{{READ_TIME}}": tr_en.get("read_time", ""),
            "{{TAGS_BADGES_HTML}}": badges_en,
            "{{BODY_HTML}}": tr_en["body_html"],
            "{{BACK_TO_BLOG_LABEL}}": labels_en["back"],
            "{{CITY_GUIDE_HREF}}": f"{prefix_root}/{city_page}",
            "{{CITY_GUIDE_LABEL}}": labels_en["city_guide"],
            "{{HEADER_HTML}}": header_root,
            "{{FOOTER_HTML}}": footer_root,
        }.items():
            out_root = out_root.replace(k, v)
        dest_root = ROOT / "blog" / f"{slug}.html"
        dest_root.parent.mkdir(parents=True, exist_ok=True)
        dest_root.write_text(out_root, encoding="utf-8")
        count += 1

    print(f"OK: {len(articles)} articles -> {count} pages générées")


if __name__ == "__main__":
    build()
