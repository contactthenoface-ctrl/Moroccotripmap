import html
import json
import re
from pathlib import Path

ROOT = Path(".")
LANGS = ["en", "fr", "es", "ar"]
BASE_URL = "https://contactthenoface-ctrl.github.io/Moroccotripmap"

MAPPING = {
    "best-time-to-visit-fes": "best_time_fes",
    "agadir-food-guide": "agadir_food_guide",
    "al-hoceima-food-guide": "al_hoceima_food_guide",
    "asilah-food-guide": "asilah_food_guide",
    "first-time-in-chefchaouen": "chefchaouen_first_time",
    "best-time-to-visit-chefchaouen": "chefchaouen_best_time",
    "akchour-waterfalls-hike": "akchour_waterfalls_hike",
    "chefchaouen-in-2-days": "chefchaouen_2_days",
    "chefchaouen-photography-guide": "chefchaouen_photography",
    "why-is-chefchaouen-blue": "why_is_chefchaouen_blue",
    "best-time-to-visit-marrakech": "best_time_marrakech",
    "fes-vs-marrakech": "fes_vs_marrakech",
    "first-time-in-marrakech": "first_time_marrakech",
    "haggling-in-marrakech-souks": "haggling_marrakech_souks",
    "marrakech-in-3-days": "marrakech_3_days",
    "marrakech-food-guide": "marrakech_food_guide",
    "marrakech-gardens-guide": "marrakech_gardens_guide",
    "marrakech-palaces-museums": "marrakech_palaces_museums",
}

def get_by_path(data, key):
    cur = data
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur

def inject_i18n(doc_html, translations):
    def repl_text(m):
        attr, key, inner = m.group(1), m.group(2), m.group(3)
        val = get_by_path(translations, key)
        if isinstance(val, str):
            return f'data-i18n="{key}"{attr}>{html.escape(val)}<'
        return m.group(0)

    # Remplace le contenu texte simple des balises portant data-i18n
    pattern = re.compile(r'data-i18n="([^"]+)"([^>]*)>([^<]*)<')
    out = pattern.sub(lambda m: f'data-i18n="{m.group(1)}"{m.group(2)}>{html.escape(get_by_path(translations, m.group(1))) if isinstance(get_by_path(translations, m.group(1)), str) else m.group(3)}<', doc_html)
    return out


ALLOWED_HTML_TAGS = {"strong", "em", "b", "i", "br", "span", "a"}

def _extract_href(attrs: str) -> str:
    low = attrs.lower()
    idx = low.find("href")
    if idx == -1:
        return ""
    eq = attrs.find("=", idx + 4)
    if eq == -1:
        return ""
    rest = attrs[eq + 1 :].lstrip()
    if not rest:
        return ""
    quote = rest[0]
    if quote in ("'", '"'):
        end = rest.find(quote, 1)
        return rest[1:end].strip() if end != -1 else ""
    return rest.split()[0].strip()

def _sanitize_i18n_html(raw: str) -> str:
    import html as _html, re as _re
    def _tag_repl(m):
        closing = bool(m.group(1))
        tag = m.group(2).lower()
        attrs = m.group(3) or ""
        if tag not in ALLOWED_HTML_TAGS:
            return ""
        if closing:
            return f"</{tag}>"
        if tag == "br":
            return "<br>"
        if tag == "a":
            href = _extract_href(attrs)
            if not href:
                return ""
            if not (
                href.startswith("/")
                or href.startswith("./")
                or href.startswith("../")
                or href.startswith("https://")
                or href.startswith("http://")
            ):
                return ""
            safe_href = _html.escape(href, quote=True)
            if href.startswith("http"):
                return f'<a href="{safe_href}" target="_blank" rel="noopener noreferrer">'
            return f'<a href="{safe_href}">'
        return f"<{tag}>"
    return _re.sub(r"<(/?)([a-zA-Z0-9]+)([^>]*)>", _tag_repl, raw)

def inject_i18n_html(doc_html, translations):
    pat = re.compile(r'(<[^>]*\bdata-i18n-html="([^"]+)"[^>]*>)([\s\S]*?)(</[^>]+>)', re.I)
    def _repl(m):
        open_t, key, _old, close_t = m.groups()
        val = get_by_path(translations, key)
        if not isinstance(val, str):
            return m.group(0)
        return f"{open_t}{_sanitize_i18n_html(val)}{close_t}"
    return pat.sub(_repl, doc_html)

def set_seo_tags(doc_html, lang, canonical_url, alternates):
    dir_val = "rtl" if lang == "ar" else "ltr"
    doc_html = re.sub(r'<html\b[^>]*>', f'<html class="scroll-smooth" dir="{dir_val}" lang="{lang}">', doc_html, count=1)

    doc_html = re.sub(r'<link\s+rel="canonical"[^>]*>\s*', "", doc_html, flags=re.I)
    doc_html = re.sub(r'<link\s+rel="alternate"\s+hreflang="[^"]*"[^>]*>\s*', "", doc_html, flags=re.I)

    tags = [f'<link rel="canonical" href="{canonical_url}" />']
    for l, url in alternates.items():
        tags.append(f'<link rel="alternate" hreflang="{l}" href="{url}" />')
    tags.append(f'<link rel="alternate" hreflang="x-default" href="{alternates.get("en", canonical_url)}" />')
    block = "\n  " + "\n  ".join(tags) + "\n"

    if "</head>" in doc_html:
        doc_html = doc_html.replace("</head>", block + "</head>", 1)
    return doc_html

def fix_relative_paths(doc_html):
    # Depuis <lang>/blog/<slug>.html, remonter de 2 niveaux vers la racine
    for prefix in ("css/", "js/", "images/", "places/", "riads/", "destinations/", "guides/", "blog/"):
        doc_html = re.sub(rf'((?:src|href|data-hero|data-topic-hero)=")\.\./{re.escape(prefix)}', rf'\1../../{prefix}', doc_html)
    doc_html = re.sub(r'((?:src|href)=")\.\./([a-z0-9_-]+(?:\.html|/[^"]*))"', r'\1../../\2"', doc_html)
    doc_html = re.sub(r'((?:src|href)=")\.\./index\.html"', r'\1../../index.html"', doc_html)
    doc_html = re.sub(r"(\.src=')\.\./", r"\1../../", doc_html)
    return doc_html

def build_articles(items):
    generated = 0
    skipped = []
    for it in items:
        raw_slug = (it.get("slug") or it.get("url") or "").removesuffix(".html").replace("_", "-")
        stem = MAPPING.get(raw_slug)
        src_html = ROOT / "blog" / f"{raw_slug}.html"
        if not src_html.exists():
            src_html = ROOT / "blog" / (it.get("url") or "")
        if not stem or not src_html.exists():
            skipped.append(raw_slug)
            continue

        langs_ok = [l for l in LANGS if (ROOT / "js/translations" / l / f"{stem}.json").exists()]
        if len(langs_ok) != 4:
            skipped.append(f"{raw_slug} ({len(langs_ok)}/4)")
            continue

        base_html = fix_relative_paths(src_html.read_text(encoding="utf-8", errors="ignore"))
        alternates = {l: f"{BASE_URL}/{l}/blog/{raw_slug}.html" for l in LANGS}

        for l in LANGS:
            t_data = json.loads((ROOT / "js/translations" / l / f"{stem}.json").read_text(encoding="utf-8"))
            page = inject_i18n(base_html, t_data)
        page = inject_i18n_html(page, t_data)
            seo_desc = get_by_path(t_data, f"{stem}.seo.description")
            if isinstance(seo_desc, str) and seo_desc.strip():
                import re as _re_seo, html as _html_seo
                page = _re_seo.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")', rf'\1{_html_seo.escape(seo_desc)}\2', page, count=1)
                page = _re_seo.sub(
            r'(<meta\s+name="description"\s+content=")[^"]*(")',
            f'\1{_html_seo.escape(seo_desc)}\2',
            page,
                )
                import re, html as _html
            page = re.sub(
            r'(<meta\s+name="description"\s+content=")[^"]*(")',
                    rf'\1{_html.escape(seo_desc)}\2',
            page,
                    count=1,
                )
            page = set_seo_tags(page, l, alternates[l], alternates)
            out_path = ROOT / l / "blog" / f"{raw_slug}.html"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(page, encoding="utf-8")
            generated += 1

    print(f"Articles générés: {generated} | Ignorés (incomplets): {len(skipped)} -> {skipped}")

def build_hubs(items):
    alternates = {l: f"{BASE_URL}/{l}/blog/" for l in LANGS}
    for l in LANGS:
        dir_val = "rtl" if l == "ar" else "ltr"
        cards = []
        for it in items:
            raw_slug = (it.get("slug") or it.get("url") or "").removesuffix(".html").replace("_", "-")
            title = (it.get("title") or {}).get(l) or (it.get("title") or {}).get("en") or raw_slug
            excerpt = (it.get("excerpt") or {}).get(l) or (it.get("excerpt") or {}).get("en") or ""
            city = (it.get("city_label") or {}).get(l) if isinstance(it.get("city_label"), dict) else ""
            stem = MAPPING.get(raw_slug)
            has_4 = stem and all((ROOT / "js/translations" / x / f"{stem}.json").exists() for x in LANGS)
            href = f"./{raw_slug}.html" if has_4 else f"../../blog/{raw_slug}.html"
            badge = f'<span class="text-xs uppercase opacity-75">{html.escape(city)}</span>' if city else ""
            cards.append(
                f'<article class="rounded-xl border p-5 flex flex-col gap-2">'
                f'{badge}'
                f'<h2 class="text-lg font-semibold"><a href="{href}">{html.escape(title)}</a></h2>'
                f'<p class="text-sm opacity-85">{html.escape(excerpt)}</p>'
                f'</article>'
            )

        alt_tags = "\n  ".join(
            [f'<link rel="alternate" hreflang="{x}" href="{u}" />' for x, u in alternates.items()]
            + [f'<link rel="alternate" hreflang="x-default" href="{alternates["en"]}" />']
        )
        doc = f"""<!doctype html>
<html lang="{l}" dir="{dir_val}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Blog — MoroccoTripMap ({l.upper()})</title>
  <link rel="canonical" href="{alternates[l]}" />
  {alt_tags}
  <link rel="stylesheet" href="../../css/style.css" />
</head>
<body class="max-w-6xl mx-auto p-6">
  <header class="mb-8 flex items-center justify-between">
    <a href="../../{l}/index.html">MoroccoTripMap</a>
    <nav class="flex gap-3 text-sm">
      <a href="../../en/blog/">EN</a>
      <a href="../../fr/blog/">FR</a>
      <a href="../../es/blog/">ES</a>
      <a href="../../ar/blog/">AR</a>
    </nav>
  </header>
  <main class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
    {"".join(cards)}
  </main>
</body>
</html>
"""
        out_idx = ROOT / l / "blog" / "index.html"
        out_idx.parent.mkdir(parents=True, exist_ok=True)
        out_idx.write_text(doc, encoding="utf-8")
    print("Hubs générés pour:", ", ".join(LANGS))

def main():
    items = json.loads((ROOT / "blog/articles.json").read_text(encoding="utf-8"))
    build_hubs(items)
    build_articles(items)

if __name__ == "__main__":
    main()
