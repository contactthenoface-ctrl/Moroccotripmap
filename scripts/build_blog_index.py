import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def _load_articles_from_json(root: Path, base_url: str = "/Moroccotripmap"):
    json_path = root / "data/blog_articles.json"
    if not json_path.exists():
        return None
    import json
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not raw:
        return None
    by_lang = {"fr": [], "en": [], "es": [], "ar": []}
    for item in raw:
        slug = item.get("slug", "")
        if not slug:
            continue
        city_key = item.get("city_key", "")
        tags_key = item.get("tags", [])
        date = item.get("date", "")
        hero = item.get("hero", f"{base_url}/images/logo.webp")
        translations = item.get("translations", {})
        for lang in "fr", "en", "es", "ar":
            tr = translations.get(lang) or translations.get("en") or next(iter(translations.values()), {})
            by_lang[lang].append({
                "slug": slug,
                "href": f"{slug}.html",
                "city_key": city_key,
                "tags_key": tags_key,
                "date": date,
                "hero": hero,
                "title": tr.get("title", slug),
                "excerpt": tr.get("excerpt", ""),
                "read_time": tr.get("read_time", ""),
            })
    return by_lang


DATA_PATH = ROOT / "blog" / "articles.json"
REF_HTML = ROOT / "index.html"
BASE = "/Moroccotripmap"

UI = {
    "fr": {
        "dir": "ltr",
        "label": "FR",
        "title": "Blog Voyage Maroc | MoroccoTripMap",
        "hero_badge": "Blog & Guides",
        "h1": "Blog Voyage Maroc",
        "subtitle": "Guides par ville, gastronomie locale et conseils pratiques pour préparer votre séjour.",
        "search_label": "Recherche",
        "search_placeholder": "Rechercher un article, un plat, une ville...",
        "city_label": "Ville",
        "all_cities": "Toutes les villes",
        "tags_label": "Tags",
        "all_tags": "Tous",
        "showing": "articles affichés",
        "empty": "Aucun article ne correspond à ces filtres.",
        "read_more": "Lire l'article",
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
        "dir": "ltr",
        "label": "EN",
        "title": "Morocco Travel Blog | MoroccoTripMap",
        "hero_badge": "Blog & Guides",
        "h1": "Morocco Travel Blog",
        "subtitle": "City guides, local food, and practical tips to plan your trip.",
        "search_label": "Search",
        "search_placeholder": "Search an article, dish, or city...",
        "city_label": "City",
        "all_cities": "All cities",
        "tags_label": "Tags",
        "all_tags": "All",
        "showing": "articles shown",
        "empty": "No articles match these filters.",
        "read_more": "Read article",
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
        "dir": "ltr",
        "label": "ES",
        "title": "Blog de Viajes a Marruecos | MoroccoTripMap",
        "hero_badge": "Blog y Guías",
        "h1": "Blog de Viajes a Marruecos",
        "subtitle": "Guías por ciudad, gastronomía local y consejos prácticos para tu viaje.",
        "search_label": "Buscar",
        "search_placeholder": "Buscar un artículo, plato o ciudad...",
        "city_label": "Ciudad",
        "all_cities": "Todas las ciudades",
        "tags_label": "Etiquetas",
        "all_tags": "Todos",
        "showing": "artículos mostrados",
        "empty": "Ningún artículo coincide con estos filtros.",
        "read_more": "Leer artículo",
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
        "dir": "rtl",
        "label": "AR",
        "title": "مدونة السفر إلى المغرب | MoroccoTripMap",
        "hero_badge": "المدونة والأدلة",
        "h1": "مدونة السفر إلى المغرب",
        "subtitle": "أدلة المدن، المطبخ المحلي ونصائح عملية لتنظيم رحلتك.",
        "search_label": "بحث",
        "search_placeholder": "ابحث عن مقال أو طبق أو مدينة...",
        "city_label": "المدينة",
        "all_cities": "كل المدن",
        "tags_label": "الوسوم",
        "all_tags": "الكل",
        "showing": "مقالات معروضة",
        "empty": "لا توجد مقالات مطابقة لهذه الفلاتر.",
        "read_more": "اقرأ المقال",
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

def extract_balanced_div(text: str, start_idx: int) -> str:
    tag_re = re.compile(r"<(/?)div\b[^>]*>", re.I)
    depth = 0
    for m in tag_re.finditer(text, start_idx):
        depth += 1 if m.group(1) == "" else -1
        if depth == 0:
            return text[start_idx:m.end()]
    return ""

def extract_shell(ref_text: str):
    head_m = re.search(r"<head\b[^>]*>(.*?)</head>", ref_text, flags=re.S | re.I)
    head_inner = head_m.group(1) if head_m else ""

    font_links = re.findall(r'<link\b[^>]*fonts[^>]*>', head_inner, flags=re.I)
    style_blocks = re.findall(r'<style\b[^>]*>.*?</style>', head_inner, flags=re.S | re.I)
    m_cfg = re.search(r"<script[^>]*>\s*tailwind\.config\s*=.*?</script>", head_inner, flags=re.S | re.I)
    tw_cfg = m_cfg.group(0) if m_cfg else ""

    extra_head = "\n  ".join(font_links + style_blocks + ([tw_cfg] if tw_cfg else []))

    header_m = re.search(r"<header\b[^>]*>.*?</header>", ref_text, flags=re.S | re.I)
    header_html = header_m.group(0) if header_m else ""

    drawer_html = ""
    if header_m and 'id="mobile-menu"' not in header_html and "id='mobile-menu'" not in header_html:
        after = ref_text[header_m.end():header_m.end() + 25000]
        m_mob = re.search(r'<div\b[^>]*id=["\']mobile-menu["\'][^>]*>', after, flags=re.I)
        if m_mob:
            drawer_html = extract_balanced_div(after, m_mob.start())

    footer_m = re.search(r"<footer\b[^>]*>.*?</footer>", ref_text, flags=re.S | re.I)
    footer_html = footer_m.group(0) if footer_m else ""
    return extra_head, header_html, drawer_html, footer_html


def fix_blog_links(html: str, prefix: str, lang: str) -> str:
    effective_lang = lang if lang in ("fr", "en", "es", "ar") else "en"
    target = f"{prefix}/{effective_lang}/blog/"
    html = re.sub(
        r'href=["\'](?:https?://[^"\']+)?(?:/Moroccotripmap)?/?(?:\./|\.\./)*(?:fr|en|es|ar)?/?blog(?:/index\.html|/)?["\']',
        f'href="{target}"',
        html,
    )
    return html
def strip_switch_language(block: str) -> str:
    return re.sub(r'onclick=["\']switchLanguage\(["\']([a-z]{2})["\']\)["\']', r'data-lang="\1"', block, flags=re.I)

def rewrite_rel_paths(block: str, prefix: str) -> str:
    if not block:
        return ""
    def repl(m):
        attr, val = m.group(1), m.group(2)
        if val.startswith(("http://", "https://", "/", "#", "mailto:", "tel:", "data:", "javascript:")):
            return m.group(0)
        return f'{attr}="{prefix}/{val.lstrip("./")}"'
    return re.sub(r'\b(href|src)=["\']([^"\']+)["\']', repl, block)

def render_index(lang: str, articles: list, out_path: Path, prefix: str, shell: tuple) -> None:
    extra_head, ref_header, ref_drawer, ref_footer = shell
    cfg = UI[lang]

    cards_data = []
    for a in articles:
        if isinstance(a, dict) and "translations" in a:
            tr = a["translations"].get(lang) or a["translations"].get("en") or next(iter(a["translations"].values()), {})
            a = {**a, "title": tr.get("title", a.get("title", "")), "excerpt": tr.get("excerpt", a.get("excerpt", "")), "read_time": tr.get("read_time", a.get("read_time", ""))}
        i18n_map = a.get("i18n") or a.get("translations") or {}
        loc = i18n_map.get(lang) or i18n_map.get("en") or i18n_map.get("fr") or next(iter(i18n_map.values()), {})
        cards_data.append({
            "slug": a["slug"],
            "href": f"{a['slug']}.html",
            "city_key": a["city_key"],
            "tags_key": a["tags_key"],
            "date": a.get("date", ""),
            "hero": a.get("hero", ""),
            "title": loc["title"],
            "excerpt": loc["excerpt"],
            "read_time": loc.get("read_time", ""),
        })

    hero_img = cards_data[0]["hero"] if cards_data and cards_data[0].get("hero") else f"{BASE}/images/home/city-marrakech.webp"

    city_options = ['<option value="">' + html.escape(cfg["all_cities"]) + "</option>"]
    for k, label in cfg["cities"].items():
        city_options.append(f'<option value="{html.escape(k)}">{html.escape(label)}</option>')

    tag_buttons = [
        f'<button type="button" data-tag="" class="mtm-tag active rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-vert text-creme border-vert">{html.escape(cfg["all_tags"])}</button>'
    ]
    for k, label in cfg["tags"].items():
        tag_buttons.append(
            f'<button type="button" data-tag="{html.escape(k)}" class="mtm-tag rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-white text-sombre border-sable/30 hover:border-vert">{html.escape(label)}</button>'
        )

    header_html = fix_blog_links(re.sub(r"""onclick=["\']switchLanguage\(["\']([a-z]{2})["\']\)["\']""", r'data-lang="\1"', rewrite_rel_paths(ref_header, prefix), flags=re.I), prefix, lang)
    drawer_html = fix_blog_links(strip_switch_language(rewrite_rel_paths(ref_drawer, prefix)), prefix, lang)
    drawer_html = fix_blog_links(strip_switch_language(rewrite_rel_paths(ref_drawer, prefix)), prefix, lang)
    footer_html = fix_blog_links(rewrite_rel_paths(ref_footer, prefix), prefix, lang)

    payload = json.dumps({
        "lang": lang,
        "label": cfg["label"],
        "base": BASE,
        "articles": cards_data,
        "cities": cfg["cities"],
        "tags": cfg["tags"],
        "showing": cfg["showing"],
        "empty": cfg["empty"],
        "read_more": cfg["read_more"],
    }, ensure_ascii=False)

    doc = f"""<!doctype html>
<html lang="{lang}" dir="{cfg['dir']}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(cfg['title'])}</title>
  <link rel="stylesheet" href="{prefix}/css/style.css" />
  {extra_head}
</head>
<body class="min-h-screen flex flex-col bg-creme text-sombre font-sans antialiased">
  {header_html}
  {drawer_html}

  <section class="relative w-full bg-vert text-creme overflow-hidden">
    <img src="{html.escape(hero_img)}" alt="{html.escape(cfg['h1'])}" class="absolute inset-0 w-full h-full object-cover opacity-30" />
    <div class="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-20">
      <p class="text-xs font-bold uppercase tracking-widest text-sable mb-2">{html.escape(cfg['hero_badge'])}</p>
      <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight mb-3">{html.escape(cfg['h1'])}</h1>
      <p class="text-creme/90 max-w-2xl text-sm sm:text-lg">{html.escape(cfg['subtitle'])}</p>
    </div>
  </section>

  <main class="flex-grow max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    <section class="bg-white rounded-2xl border border-sable/20 p-4 sm:p-6 shadow-sm space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div class="md:col-span-2">
          <label for="mtm-search" class="block text-xs font-bold uppercase tracking-wider text-sombre/70 mb-1.5">{html.escape(cfg['search_label'])}</label>
          <input id="mtm-search" type="search" placeholder="{html.escape(cfg['search_placeholder'])}" class="w-full rounded-xl border border-sable/30 bg-creme px-4 py-2.5 text-sm focus:outline-none focus:border-vert" />
        </div>
        <div>
          <label for="mtm-city" class="block text-xs font-bold uppercase tracking-wider text-sombre/70 mb-1.5">{html.escape(cfg['city_label'])}</label>
          <select id="mtm-city" class="w-full rounded-xl border border-sable/30 bg-creme px-3.5 py-2.5 text-sm focus:outline-none focus:border-vert">
            {"".join(city_options)}
          </select>
        </div>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-3 pt-1">
        <div class="flex flex-wrap items-center gap-2" id="mtm-tags">
          <span class="text-xs font-bold uppercase tracking-wider text-sombre/70 me-1">{html.escape(cfg['tags_label'])}:</span>
          {"".join(tag_buttons)}
        </div>
        <span id="mtm-count" class="text-xs font-semibold text-sombre/70"></span>
      </div>
    </section>

    <div class="max-w-7xl mx-auto px-4 pt-6"><div class="relative overflow-hidden rounded-2xl aspect-[21/9] bg-sombre shadow-sm"><img src="{prefix}/images/blog-hero.webp" alt="MoroccoTripMap Blog" class="w-full h-full object-cover" loading="eager" /></div></div>
<section id="mtm-grid" class="mt-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"></section>
  </main>

  {footer_html}

  <script id="mtm-blog-data" type="application/json">{payload}</script>
  <script>
  (function () {{
    const data = JSON.parse(document.getElementById("mtm-blog-data").textContent);
    const searchEl = document.getElementById("mtm-search");
    const cityEl = document.getElementById("mtm-city");
    const tagsWrap = document.getElementById("mtm-tags");
    const gridEl = document.getElementById("mtm-grid");
    const countEl = document.getElementById("mtm-count");
    let activeTag = "";

    const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[c]));

    // 1. Menu langue (capture pour prendre le dessus sur d'anciens handlers si besoin)
    if (!window.__mtmNavInit) {{
        window.__mtmNavInit = true;
        const langBtn = document.getElementById("lang-menu-button");
        const langDrop = document.getElementById("lang-menu-dropdown");
        const mobBtn = document.getElementById("mobile-menu-button");
        const mobMenu = document.getElementById("mobile-menu");
        const base = (typeof data !== "undefined" && data && data.base) ? data.base : "/Moroccotripmap";

        if (langBtn && langDrop) {{
          langBtn.addEventListener("click", (e) => {{
            e.preventDefault();
            e.stopPropagation();
            langDrop.classList.toggle("hidden");
            if (mobMenu) mobMenu.classList.add("hidden");
          }});
        }}

        if (mobBtn && mobMenu) {{
          mobBtn.addEventListener("click", (e) => {{
            e.preventDefault();
            e.stopPropagation();
            mobMenu.classList.toggle("hidden");
            if (langDrop) langDrop.classList.add("hidden");
          }});
        }}

        document.querySelectorAll("[data-lang]").forEach((btn) => {{
          btn.addEventListener("click", (e) => {{
            e.preventDefault();
            const code = btn.getAttribute("data-lang");
            if (code) window.location.href = `${{base}}/${{code}}/blog/`;
          }});
        }});

        document.addEventListener("click", (e) => {{
          if (langDrop && !langDrop.contains(e.target) && (!langBtn || !langBtn.contains(e.target))) {{
            langDrop.classList.add("hidden");
          }}
        }});
      }}
  </script>
  <script src="{prefix}/js/blog-index.js"></script>
<script src="{prefix}/js/blog-nav.js"></script>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")


def main():
    loaded = _load_articles_from_json(ROOT)
    if loaded:
        globals()["ARTICLES"] = loaded
    if loaded:
        if isinstance(loaded, dict):
            by_slug = {}
            for lang_code, items in loaded.items():
                if not isinstance(items, list):
                    continue
                for it in items:
                    if not isinstance(it, dict) or not it.get("slug"):
                        continue
                    slug = it["slug"]
                    entry = by_slug.setdefault(slug, {
                        "slug": slug,
                        "href": f"{slug}.html",
                        "city_key": it.get("city_key", ""),
                        "tags_key": it.get("tags_key") or it.get("tags", []),
                        "date": it.get("date", ""),
                        "hero": it.get("hero", "/Moroccotripmap/images/logo.webp"),
                        "translations": {},
                        "i18n": {},
                    })
                    tr_item = {
                        "title": it.get("title", slug),
                        "excerpt": it.get("excerpt", ""),
                        "read_time": it.get("read_time", ""),
                    }
                    entry["translations"][lang_code] = tr_item
                    entry["i18n"][lang_code] = tr_item
            articles = []
            for slug, entry in by_slug.items():
                tr = entry["translations"]
                tr_en = tr.get("en") or next(iter(tr.values()), {})
                entry["title"] = tr_en.get("title", slug)
                entry["excerpt"] = tr_en.get("excerpt", "")
                entry["read_time"] = tr_en.get("read_time", "")
                articles.append(entry)
        else:
            articles = []
            for item in loaded:
                if not isinstance(item, dict):
                    continue
                tr = item.get("translations", {})
                tr_en = tr.get("en") or next(iter(tr.values()), {}) if isinstance(tr, dict) and tr else {}
                articles.append({
                    "slug": item["slug"],
                    "href": f"{item['slug']}.html",
                    "city_key": item.get("city_key", ""),
                    "tags_key": item.get("tags", []),
                    "date": item.get("date", ""),
                    "hero": item.get("hero", "/Moroccotripmap/images/logo.webp"),
                    "title": tr_en.get("title", item["slug"]),
                    "excerpt": tr_en.get("excerpt", ""),
                    "read_time": tr_en.get("read_time", ""),
                    "translations": tr if isinstance(tr, dict) else {},
                    "i18n": tr if isinstance(tr, dict) else {},
                })
    else:
        articles = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ref_text = REF_HTML.read_text(encoding="utf-8") if REF_HTML.exists() else ""
    shell = extract_shell(ref_text)
    for lang in ("fr", "en", "es", "ar"):
        render_index(lang, articles, ROOT / lang / "blog" / "index.html", "../..", shell)
    render_index("fr", articles, ROOT / "blog" / "index.html", "..", shell)
    print(f"OK: {len(articles)} articles -> 5 index générés")

if __name__ == "__main__":
    main()
