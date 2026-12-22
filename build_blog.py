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

def _mtm_normalize_img_paths(html: str) -> str:
    import re as _r
    html = _r.sub(r'(?i)(?:\.\./)+images/', '/Moroccotripmap/images/', html)
    html = _r.sub(r'(?i)/(?:en|fr|es|ar)/images/', '/Moroccotripmap/images/', html)
    aliases = {
        "/Moroccotripmap/images/marrakech/marrakech-food-guide.webp": "/Moroccotripmap/images/marrakech/marrakech-food-guide-hero.webp",
        "/Moroccotripmap/images/fes/best-time-to-visit-marrakech-hero.webp": "/Moroccotripmap/images/fes/hero.webp",
        "/Moroccotripmap/images/fes/al-attarine-madrasa.webp": "/Moroccotripmap/images/fes/al-quaraouiyine.webp",
        "/Moroccotripmap/images/fes/bou-inania-madrasa.webp": "/Moroccotripmap/images/fes/bab-bou-jeloud.webp",
        "/Moroccotripmap/images/fes/fes-medina.webp": "/Moroccotripmap/images/fes/fes-el-bali.webp",
    }
    for bad, good in aliases.items():
        if Path(good.replace("/Moroccotripmap/", "")).exists():
            html = html.replace(bad, good)
    return html


AR_MARRAKECH_VENUES = {
    "Le Trou Au Mur": "لو ترو أو مور",
    "Cafe Kessabine": "مقهى القصابين",
    "Chez Lamine": "عند لمين",
    "Plus 61": "61 بلوس",
    "Royal Mansour": "رويال منصور",
    "La Mamounia": "المأمونية",
    "Stoked to Travel": "ستوكد تو ترافل",
    "L'Mida": "لميدا",
    "Nomad": "نوماد",
    "Terrasse des Épices": "تيراس دي إيبيس",
    "Atay Café": "أتاي كافيه",
    "Dar Moha": "دار موحا",
    "Le Jardin": "لو جاردان",
    "Sahbi Sahbi": "صاحبي صاحبي",
    "The Midnight Blue Elephant": "ذا ميدنايت بلو إليفانت",
}

def _apply_ar_venue_transliterations(html: str, lang: str) -> str:
    if lang != "ar":
        return html
    for old, new in AR_MARRAKECH_VENUES.items():
        html = html.replace(old, new)
    html = re.sub(r'(?:>>|>|<|▸|▹|›|‹|◀)?\s*(?:عرض\ الإجابة|عرض\ المعلومات)', '◀ عرض المعلومات', html)
    return html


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
            page = inject_i18n_html(base_html, t_data)
            seo_title = get_by_path(t_data, f"{stem}.seo.title")
            if isinstance(seo_title, str) and seo_title.strip():
                import re as _re_title, html as _html_title
                _safe_title = _html_title.escape(_html_title.unescape(seo_title.strip()))
                page = _re_title.sub(
                    r'(<title\b[^>]*>)[^<]*(</title>)',
                    rf'\1{_safe_title}\2',
                    page,
                    count=1,
                    flags=_re_title.I,
                )
            seo_desc = get_by_path(t_data, f"{stem}.seo.description")
            if isinstance(seo_desc, str) and seo_desc.strip():
                import re as _re_seo, html as _html_seo
                page = _re_seo.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")', rf'\1{_html_seo.escape(seo_desc)}\2', page, count=1)
            page = set_seo_tags(page, l, alternates[l], alternates)
            out_path = ROOT / l / "blog" / f"{raw_slug}.html"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            page = _apply_ar_venue_transliterations(page, "ar" if "/ar/" in str(out_path).replace("\\", "/") or str(out_path).startswith("ar/") else "")
            out_path.write_text(_mtm_normalize_img_paths(page), encoding="utf-8")
            generated += 1

    print(f"Articles générés: {generated} | Ignorés (incomplets): {len(skipped)} -> {skipped}")

# --- HUB_SHELL_INJECTED ---
HUB_TW_CONFIG = "<script>\n    tailwind.config = {\n      theme: {\n        extend: {\n          colors: { creme: "#F6F3EB", vert: "#185336", sable: "#C29862", sombre: "#1A1A1A" },\n          borderRadius: {\n            'xl': '1rem',\n            '2xl': '1.5rem',\n            '3xl': '2rem',\n          }\n        }\n      }\n    }\n  </script>"
HUB_HEADER = '<header class="sticky top-0 z-50 bg-[#F6F3EB]/90 backdrop-blur-md border-b border-sable/10 transition-all">\n    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">\n      <a class="flex items-center gap-3 group shrink-0" href="../../index.html">\n        <img alt="MoroccoTripMap Logo" class="h-12 sm:h-14 w-auto object-contain" onerror="this.onerror=null; this.src=\'/Moroccotripmap/images/logo.webp\';" src="/Moroccotripmap/images/logo.webp" />\n      </a>\n\n      <nav class="hidden md:flex items-center gap-6 lg:gap-8 text-base font-medium text-sombre/80">\n        <a class="hover:text-vert transition" href="../../destinations.html" data-i18n="nav.destinations">Destinations</a>\n        <div class="relative inline-block text-left" id="categories-menu-container">\n          <button onclick="document.getElementById(\'categories-menu-dropdown\').classList.toggle(\'hidden\')" class="flex items-center gap-1.5 hover:text-vert transition" type="button">\n            <span data-i18n="nav.categories">Categories</span>\n            <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>\n          </button>\n          <div id="categories-menu-dropdown" class="hidden absolute left-0 mt-3 w-56 bg-white border border-sable/20 rounded-xl shadow-lg z-50 overflow-hidden py-1">\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] hover:text-vert transition" href="../../riads/index.html" data-i18n="nav.cat_stays">Stays &amp; Riads</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] hover:text-vert transition" href="../../gastronomy/" data-i18n="nav.cat_gastronomy">Gastronomy</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] hover:text-vert transition" href="../../experiences/index.html" data-i18n="nav.cat_experiences">Experiences</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] hover:text-vert transition" href="../../destinations.html" data-i18n="nav.cat_museums">Monuments &amp; Museums</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] hover:text-vert transition" href="../../transport/index.html" data-i18n="nav.cat_transport">Transport &amp; Rental</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] hover:text-vert transition" href="../../programmes/index.html" data-i18n="nav.cat_itineraries">Itineraries</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] hover:text-vert transition" href="../../guides/index.html" data-i18n="nav.cat_guides">Travel Guides</a>\n          </div>\n        </div>\n        <a class="hover:text-vert transition" href="../../guides/histoire.html" data-i18n="nav.history">Market</a>\n        <a class="text-vert font-bold transition" href="./" data-i18n="nav.blog">Blog</a>\n        <a class="hover:text-vert transition" href="../../contact.html" data-i18n="nav.contact">Contact</a>\n      </nav>\n\n      <div class="flex items-center gap-2 sm:gap-4">\n        <div class="relative inline-block text-left" id="lang-menu-container">\n          <button id="lang-menu-button" class="flex items-center gap-2 bg-white border border-sable/20 text-sm font-semibold rounded-xl px-3 py-2 outline-none text-sombre cursor-pointer hover:border-sable transition" type="button">\n            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30" width="20" height="15" class="rounded-sm shadow-sm"><clipPath id="s"><path d="M0,0 v30 h60 v-30 z"/></clipPath><clipPath id="t"><path d="M30,15 h30 v15 z v-15 h-30 z h-30 v-15 z v15 h30 z"/></clipPath><g clip-path="url(#s)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#t)" stroke="#C8102E" stroke-width="4"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>\n            <span id="current-lang-label">EN</span>\n            <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>\n          </button>\n\n          <div id="lang-menu-dropdown" class="hidden absolute right-0 mt-2 w-32 bg-white border border-sable/20 rounded-xl shadow-lg z-50 overflow-hidden">\n            <button onclick="switchLanguage(\'en\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30" width="20" height="15" class="rounded-sm shadow-sm"><clipPath id="s2"><path d="M0,0 v30 h60 v-30 z"/></clipPath><clipPath id="t2"><path d="M30,15 h30 v15 z v-15 h-30 z h-30 v-15 z v15 h30 z"/></clipPath><g clip-path="url(#s2)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#t2)" stroke="#C8102E" stroke-width="4"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>\n              English\n            </button>\n            <button onclick="switchLanguage(\'fr\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3 2" width="20" height="15" class="rounded-sm shadow-sm"><rect width="3" height="2" fill="#ED2939"/><rect width="2" height="2" fill="#fff"/><rect width="1" height="2" fill="#002395"/></svg>\n              Français\n            </button>\n            <button onclick="switchLanguage(\'es\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 500" width="20" height="15" class="rounded-sm shadow-sm"><rect width="750" height="500" fill="#c60b1e"/><rect y="125" width="750" height="250" fill="#ffc400"/></svg>\n              Español\n            </button>\n            <button onclick="switchLanguage(\'ar\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-[#F6F3EB] transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600" width="20" height="15" class="rounded-sm shadow-sm"><rect width="900" height="600" fill="#c1272d"/><polygon fill="none" stroke="#006233" stroke-width="15" points="450,170 361,441 593,273 307,273 639,441"/></svg>\n              العربية\n            </button>\n          </div>\n        </div>\n\n        <button onclick="document.getElementById(\'mobile-menu\').classList.toggle(\'hidden\')" id="mobile-menu-btn" class="md:hidden bg-white p-2 rounded-xl border border-sable/20 text-sombre hover:text-vert transition focus:outline-none" type="button">\n          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"></path></svg>\n        </button>\n      </div>\n    </div>\n\n    <!-- Menu mobile -->\n    <div class="hidden md:hidden absolute top-20 left-0 w-full bg-[#F6F3EB]/95 backdrop-blur-md border-b border-sable/15 shadow-xl px-6 py-6 transition-all max-h-[80vh] overflow-y-auto z-50" id="mobile-menu">\n      <div class="flex items-center justify-between pb-4 mb-4 border-b border-sable/20">\n        <span class="text-xs font-bold text-sable uppercase tracking-wider" data-i18n="mobile_menu.language_title">Language / Langue</span>\n        <div class="flex gap-2">\n          <button onclick="switchLanguage(\'en\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">EN</button>\n          <button onclick="switchLanguage(\'fr\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">FR</button>\n          <button onclick="switchLanguage(\'es\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">ES</button>\n          <button onclick="switchLanguage(\'ar\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">AR</button>\n        </div>\n      </div>\n\n      <nav class="flex flex-col gap-3 text-base font-medium text-sombre/90">\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../index.html">\n          <span data-i18n="nav.home">Home</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../destinations.html">\n          <span data-i18n="nav.cities">Cities &amp; Destinations</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <div>\n          <button onclick="toggleMobileCategories()" class="w-full flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold text-left" type="button">\n            <span data-i18n="nav.categories">Categories</span>\n            <svg id="categories-arrow" class="w-4 h-4 transform transition-transform duration-200 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>\n          </button>\n          <div id="mobile-categories-dropdown" class="hidden flex flex-col gap-2 pl-11 py-2 mt-1 border-l-2 border-sable/30 text-sm">\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../riads/index.html" data-i18n="nav.cat_stays">Stays &amp; Riads</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../gastronomy/" data-i18n="nav.cat_gastronomy">Gastronomy</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../experiences/index.html" data-i18n="nav.cat_experiences">Experiences</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../destinations.html" data-i18n="nav.cat_museums">Monuments &amp; Museums</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../transport/index.html" data-i18n="nav.cat_transport">Transport &amp; Rental</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../programmes/index.html" data-i18n="nav.cat_itineraries">Itineraries</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../guides/index.html" data-i18n="nav.cat_guides">Travel Guides</a>\n          </div>\n        </div>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../guides/histoire.html">\n          <span data-i18n="nav.history">History of Morocco</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="./">\n          <span data-i18n="nav.blog">Blog</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../contact.html">\n          <span data-i18n="nav.contact">Contact</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n      </nav>\n<a href="best-time-to-visit-chefchaouen.html" data-city="Chefchaouen" data-category="Guides" data-slug="best-time-to-visit-chefchaouen" class="blog-card group bg-white rounded-3xl overflow-hidden border border-sable/20 shadow-sm hover:shadow-md transition flex flex-col">\n          <div class="h-48 overflow-hidden relative">\n            <img src="/Moroccotripmap/images/chefchaouen/best-time-to-visit-chefchaouen-hero.webp" alt="Best Time to Visit Chefchaouen: A Complete Season-by-Season Guide" class="w-full h-full object-cover group-hover:scale-105 transition duration-300" />\n            <span data-ch-card-cat class="absolute top-3 left-3 bg-vert text-white text-xs font-bold px-3 py-1 rounded-full">City Guides</span>\n          </div>\n          <div class="p-5 flex-grow flex flex-col justify-between space-y-3">\n            <div class="space-y-2">\n              <div class="flex items-center justify-between text-xs font-semibold text-sable">\n                <span data-ch-card-city>Chefchaouen</span>\n              </div>\n              <h3 data-ch-card-title class="text-lg font-bold text-vert group-hover:text-sombre transition leading-snug">Best Time to Visit Chefchaouen: A Complete Season-by-Season Guide</h3>\n              <p data-ch-card-desc class="text-sm text-sombre/80 line-clamp-3 leading-relaxed">Discover the best time to visit Chefchaouen for mild weather, fewer crowds, photography, and hiking in the Rif Mountains.</p>\n            </div>\n            <div class="pt-2 text-xs font-bold text-vert group-hover:translate-x-1 transition inline-flex items-center">\n              <span data-ch-card-cta>Read Guide →</span>\n            </div>\n          </div>\n        </a>\n      </div>\n  </header>'
HUB_FOOTER = '<footer class="bg-vert text-creme pt-12 pb-8 px-4 sm:px-6 lg:px-8 mt-16 rounded-t-3xl">\n    <div class="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-8 mb-12">\n      <div>\n        <h3 class="text-xl font-bold mb-3 text-white">Morocco<span class="text-sable">TripMap</span></h3>\n        <p class="text-xs text-creme/80 leading-relaxed" data-i18n-html="footer.about_text">\n          Discover. Plan. Experience Morocco.<br/>\n          The premier tourism directory and cultural travel guide for visitors exploring Morocco.\n        </p>\n      </div>\n      <div>\n        <h4 class="text-sm font-semibold text-sable mb-3 uppercase tracking-wider" data-i18n="footer.recommended_title">Recommended Pages</h4>\n        <ul class="text-xs space-y-2 text-creme/80">\n          <li><a class="hover:text-white transition" href="../../marrakech.html" data-i18n="footer.link_marrakech">Marrakech Travel Guide</a></li>\n          <li><a class="hover:text-white transition" href="../../fes.html" data-i18n="footer.link_fes">Fes Travel Guide</a></li>\n          <li><a class="hover:text-white transition" href="../../azilal.html" data-i18n="azilal_page.footer_link">Azilal Travel Guide</a></li>\n          <li><a class="hover:text-white transition" href="../../sidi-ifni.html" data-i18n="footer.link_sidi_ifni">Sidi Ifni Wild Coast</a></li>\n          <li><a class="hover:text-white transition" href="../../tiznit.html" data-i18n="footer.link_tiznit">Tiznit Silver City</a></li>\n          <li><a class="hover:text-white transition" href="../../agadir.html" data-i18n="footer.link_agadir">Agadir Sun & Beach</a></li>\n          <li><a class="hover:text-white transition" href="../../chefchaouen.html" data-i18n="footer.link_chefchaouen">Chefchaouen Blue Pearl</a></li>\n          <li><a class="hover:text-white transition" href="../../casablanca.html" data-i18n="footer.link_casablanca">Casablanca Guide</a></li>\n          <li><a class="hover:text-white transition" href="./" data-i18n="footer.link_blog">Travel Blog & Tips</a></li>\n          <li><a class="hover:text-white transition font-semibold text-sable" href="../../destinations.html" data-i18n="footer.link_all_destinations">All Destinations →</a></li>\n        </ul>\n      </div>\n      <div>\n        <h4 class="text-sm font-semibold text-sable mb-3 uppercase tracking-wider" data-i18n="footer.categories_title">Travel Categories</h4>\n        <ul class="text-xs space-y-2 text-creme/80">\n          <li><a class="hover:text-white transition" href="../../riads/index.html" data-i18n="footer.link_stays">Authentic Riads &amp; Hotels</a></li>\n          <li><a class="hover:text-white transition" href="../../gastronomy/" data-i18n="footer.link_restaurants">Moroccan Gastronomy &amp; Food</a></li>\n          <li><a class="hover:text-white transition" href="../../experiences/index.html" data-i18n="footer.link_experiences">Desert Tours &amp; Activities</a></li>\n          <li><a class="hover:text-white transition" href="../../transport/index.html" data-i18n="footer.link_transport">Transport &amp; Rental Cars</a></li>\n          <li><a class="hover:text-white transition" href="../../programmes/index.html" data-i18n="footer.link_itineraries">Circuits &amp; Itineraries</a></li>\n          <li><a class="hover:text-white transition" href="./" data-i18n="footer.link_blog">Travel Blog &amp; Tips</a></li>\n        </ul>\n      </div>\n      <div>\n        <h4 class="text-sm font-semibold text-sable mb-3 uppercase tracking-wider" data-i18n="footer.connect_title">Connect</h4>\n        <p class="text-xs text-creme/80 mb-3" data-i18n="footer.youtube_text">Follow our YouTube channel for video travel guides:</p>\n        <a class="inline-flex items-center gap-2 bg-red-600 text-white text-xs font-semibold px-3 py-2 rounded-xl hover:bg-red-700 transition" href="https://youtube.com/@moroccotripmap" rel="noopener noreferrer" target="_blank">\n          <svg class="w-4 h-4 rtl:rotate-180" fill="currentColor" viewBox="0 0 24 24"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"></path></svg>\n          @moroccotripmap\n        </a>\n      </div>\n    </div>\n    <div class="max-w-7xl mx-auto border-t border-creme/10 pt-6 flex flex-col sm:flex-row justify-between items-center gap-3 text-xs text-creme/70">\n      <p data-i18n="footer.copyright">© MoroccoTripMap. All rights reserved.</p>\n      <p>Created by <a class="text-sable underline font-semibold hover:text-white transition" href="https://kamliseo.com" rel="noopener noreferrer" target="_blank">Kamliseo</a></p>\n    </div>\n  </footer>'

GUARD_JS = '  <script>\n  (function () {\n    const langs = [\'en\', \'fr\', \'es\', \'ar\'];\n    function targetBlogUrl(lang) {\n      const m = location.pathname.match(/^(.*\\/)(en|fr|es|ar)\\/blog(\\/.*)?$/);\n      if (m) return m[1] + lang + \'/blog/\';\n      return \'../../\' + lang + \'/blog/\';\n    }\n    window.switchLanguage = function (lang) {\n      const raw = String(lang || \'\').toLowerCase().trim();\n      if (!langs.includes(raw)) return;\n      localStorage.setItem(\'preferred_lang\', raw);\n      location.href = targetBlogUrl(raw);\n    };\n    document.addEventListener(\'click\', function (e) {\n      const el = e.target.closest(\'[data-lang], [data-locale], [onclick*="switchLanguage"]\');\n      if (!el) return;\n      const attr = (el.getAttribute(\'data-lang\') || el.getAttribute(\'data-locale\') || \'\').toLowerCase().trim();\n      const onclick = el.getAttribute(\'onclick\') || \'\';\n      const match = onclick.match(/switchLanguage\\([\'"]([a-z]{2})[\'"]\\)/i);\n      const raw = langs.includes(attr) ? attr : (match ? match[1].toLowerCase() : \'\');\n      if (langs.includes(raw)) {\n        e.preventDefault();\n        /* neutralized */\n        window.switchLanguage(raw);\n      }\n    }, true);\n  })();\n  </script>'







def _mtm_inject_nav_fix(html: str) -> str:
    html = re.sub(r'<script[^>]*data-mtm-nav-fix[^>]*>.*?</script>\s*', '', html, flags=re.S)
    if "</body>" in html:
        return html.replace("</body>", MTM_NAV_FIX + "\n</body>", 1)
    return html + "\n" + MTM_NAV_FIX + "\n"

MTM_NAV_FIX = '<script data-mtm-nav-fix="8">(function(){\nif(window.__mtmNavFix7)return;window.__mtmNavFix7=true;\nvar LANGS=["en","fr","es","ar"];\nfunction targetUrl(lang){\n  var m=location.pathname.match(/^(.*\\/)(en|fr|es|ar)(\\/blog(?:\\/.*)?)$/);\n  return m?m[1]+lang+m[3]:"/Moroccotripmap/"+lang+"/blog/";\n}\nfunction isOpen(el){\n  if(!el)return false;\n  var cs=getComputedStyle(el);\n  return !el.classList.contains("hidden") && cs.display!=="none" && cs.visibility!=="hidden";\n}\nfunction setPanel(id,open){\n  var el=document.getElementById(id);if(!el)return null;\n  el.classList.toggle("hidden",!open);\n  if(open){\n    if(id==="mobile-categories-dropdown"||id==="lang-menu-dropdown"){\n      el.style.setProperty("display","flex","important");\n    }else{\n      el.style.setProperty("display","block","important");\n    }\n  }else{\n    el.style.setProperty("display","none","important");\n  }\n  return open;\n}\nfunction togglePanel(id){\n  var el=document.getElementById(id);if(!el)return null;\n  return setPanel(id,!isOpen(el));\n}\nwindow.toggleMobileCategories=function(e){\n  if(e&&e.preventDefault)e.preventDefault();\n  var open=togglePanel("mobile-categories-dropdown");\n  var ar=document.getElementById("categories-arrow");\n  if(ar&&open!==null)ar.classList.toggle("rotate-180",open);\n};\nwindow.switchLanguage=function(lang){\n  var code=String(lang||"").toLowerCase().trim();\n  if(LANGS.indexOf(code)===-1)return;\n  try{localStorage.setItem("preferred_lang",code);}catch(_){}\n  location.assign(targetUrl(code));\n};\nfunction wire(){\n  var langBtn=document.getElementById("lang-menu-button");\n  if(langBtn && !langBtn.dataset.mtm7){\n    langBtn.dataset.mtm7="1";\n    langBtn.addEventListener("click",function(e){\n      e.preventDefault();e.stopPropagation();\n      setPanel("categories-menu-dropdown",false);\n      togglePanel("lang-menu-dropdown");\n    });\n  }\n  var mobBtn=document.getElementById("mobile-menu-btn");\n  if(mobBtn && !mobBtn.dataset.mtm7){\n    mobBtn.dataset.mtm7="1";\n    mobBtn.removeAttribute("onclick");\n    mobBtn.addEventListener("click",function(e){\n      e.preventDefault();e.stopPropagation();\n      togglePanel("mobile-menu");\n    });\n  }\n  document.querySelectorAll(\'[onclick*="toggleMobileCategories"]\').forEach(function(btn){\n    if(btn.dataset.mtm7)return;\n    btn.dataset.mtm7="1";\n    btn.removeAttribute("onclick");\n    btn.addEventListener("click",function(e){window.toggleMobileCategories(e);});\n  });\n  document.querySelectorAll(\'#lang-menu-dropdown [onclick*="switchLanguage"], #mobile-menu [onclick*="switchLanguage"], [data-lang], [data-locale]\').forEach(function(el){\n    if(el.dataset.mtm7)return;\n    var code=el.getAttribute("data-lang")||el.getAttribute("data-locale")||"";\n    if(!code){\n      var oc=el.getAttribute("onclick")||"";\n      var m=oc.match(/switchLanguage\\([\'"]([a-z]{2})[\'"]\\)/i);\n      if(m)code=m[1];\n    }\n    code=code.toLowerCase().trim();\n    if(LANGS.indexOf(code)!==-1){\n      el.dataset.mtm7="1";\n      el.removeAttribute("onclick");\n      el.addEventListener("click",function(e){\n        e.preventDefault();e.stopPropagation();\n        window.switchLanguage(code);\n      });\n    }\n  });\n}\nif(document.readyState==="loading"){\n  document.addEventListener("DOMContentLoaded",wire);\n}else{\n  wire();\n}\nsetTimeout(wire,250);\ndocument.addEventListener("click",function(e){\n  var t=e.target;if(!t||!t.closest)return;\n  ["lang-menu-dropdown","categories-menu-dropdown"].forEach(function(id){\n    var dd=document.getElementById(id);\n    var btn=id==="lang-menu-dropdown"?document.getElementById("lang-menu-button"):document.querySelector("#categories-menu-container > button");\n    if(dd&&isOpen(dd)&&!dd.contains(t)&&!(btn&&btn.contains(t))){\n      setPanel(id,false);\n    }\n  });\n});\n})();</script>'
def _mtm_finalize_hub(page, lang):
    import re as _re
    titles = {
        "en": "Morocco Travel Blog",
        "fr": "Blog Voyage Maroc",
        "es": "Blog de Viajes a Marruecos",
        "ar": "مدونة السفر إلى المغرب",
    }
    seo_descs = {
    "en": "Complete Morocco travel blog: city guides, itineraries, local food, architecture, and practical tips to plan your trip across Marrakech, Chefchaouen, Fes, and the coast.",
    "fr": "Blog voyage Maroc complet : guides par ville, itinéraires, gastronomie locale, architecture et conseils pratiques pour préparer votre séjour à Marrakech, Chefchaouen, Fès et sur la côte.",
    "es": "Blog completo de viajes a Marruecos: guías por ciudad, itinerarios, gastronomía local, arquitectura y consejos prácticos para organizar tu ruta.",
    "ar": "مدونة سفر شاملة إلى المغرب: أدلة المدن، مسارات الرحلات، المأكولات المحلية، العمارة ونصائح عملية لتخطيط رحلتك.",
}

    descs = {
            "en": "Field guides, city itineraries, Moroccan gastronomy, architecture, and practical travel notes.",
            "fr": "Guides terrain, itinéraires, gastronomie marocaine, architecture et conseils pratiques.",
            "es": "Guías prácticas, itinerarios, gastronomía marroquí, arquitectura y consejos de viaje.",
            "ar": "أدلة ميدانية ومسارات مدن ومأكولات مغربية وعمارة ونصائح عملية للسفر.",
        }
    hero = (
        '<section data-mtm-hero="1" class="w-full bg-[#185336] text-white">'
        '<div class="max-w-[90rem] mx-auto px-4 sm:px-8 lg:px-12 py-12 sm:py-16">'
        '<nav class="text-xs font-semibold tracking-widest uppercase text-[#C29862] mb-3" aria-label="Breadcrumb">'
        '<a href="../../index.html" class="hover:underline">Home</a>'
        '<span class="mx-2 text-white/60">/</span>'
        '<span class="text-white">Blog</span>'
        '</nav>'
        f'<h1 class="text-3xl sm:text-5xl font-bold tracking-tight mb-3">{titles.get(lang, titles["en"])}</h1>'
        f'<p class="text-white/90 text-base sm:text-lg max-w-3xl">{seo_descs.get(lang, descs.get(lang, descs["en"]))}</p>'
        '</div></section>'
    )
    page = _re.sub(r'<section[^>]*data-mtm-hero="1"[^>]*>.*?</section>\s*', '', page, flags=_re.S)
    page = _re.sub(r'<div[^>]*>\s*(?:<p[^>]*>\s*Home\s*/\s*Blog.*?</p>\s*)?<p[^>]*>\s*MOROCCOTRIPMAP.*?</p>\s*<h1[^>]*>.*?</h1>.*?</div>', '', page, flags=_re.S | _re.I)
    if '</header>' in page and 'data-mtm-hero="1"' not in page:
        page = _re.sub(r'(</header>)', r'\1\n' + hero, page, count=1)
    page = _re.sub(r"Market\s+of\s+Morocco", "History of Morocco", page, flags=_re.I)
    page = _re.sub(r'<script data-mtm-hub-fix="1">.*?</script>\s*', '', page, flags=_re.S)
    page = page[0] if isinstance(page, tuple) else page
    page = str(page)
    page = _mtm_inject_nav_fix(page)

    return page

def build_hubs(items):
    import json as _json

    labels_ui = {
        "en": {
            "search_ph": "Search city, dish, guide or keyword...",
            "all_cities": "All cities",
            "all_tags": "All topics",
            "reset": "Reset",
            "showing": "articles",
            "empty": "No articles match this filter.",
            "home": "Home",
            "blog": "Blog",
            "kicker": "MOROCCOTRIPMAP",
            "title": "Blog",
        },
        "fr": {
            "search_ph": "Rechercher une ville, un plat, un guide...",
            "all_cities": "Toutes les villes",
            "all_tags": "Tous les thèmes",
            "reset": "Réinitialiser",
            "showing": "articles",
            "empty": "Aucun article ne correspond à ce filtre.",
            "home": "Accueil",
            "blog": "Blog",
            "kicker": "MOROCCOTRIPMAP",
            "title": "Blog",
        },
        "es": {
            "search_ph": "Buscar ciudad, plato, guía o palabra clave...",
            "all_cities": "Todas las ciudades",
            "all_tags": "Todos los temas",
            "reset": "Restablecer",
            "showing": "artículos",
            "empty": "Ningún artículo coincide con este filtro.",
            "home": "Inicio",
            "blog": "Blog",
            "kicker": "MOROCCOTRIPMAP",
            "title": "Blog",
        },
        "ar": {
            "search_ph": "ابحث عن مدينة أو طبق أو دليل...",
            "all_cities": "كل المدن",
            "all_tags": "كل المواضيع",
            "reset": "إعادة ضبط",
            "showing": "مقالات",
            "empty": "لا توجد مقالات مطابقة لهذا الفلتر.",
            "home": "الرئيسية",
            "blog": "المدونة",
            "kicker": "MOROCCOTRIPMAP",
            "title": "المدونة",
        },
    }

    for l in LANGS:
        dir_val = "rtl" if l == "ar" else "ltr"
        ui = labels_ui.get(l, labels_ui["en"])
        records = []
        cities_set = set()
        tags_set = set()

        for it in items:
            raw_slug = (it.get("slug") or it.get("url") or "").removesuffix(".html").replace("_", "-")
            title_obj = it.get("title")
            title = title_obj.get(l) or title_obj.get("en") or raw_slug if isinstance(title_obj, dict) else str(title_obj or raw_slug)
            excerpt_obj = it.get("excerpt")
            excerpt = excerpt_obj.get(l) or excerpt_obj.get("en") or "" if isinstance(excerpt_obj, dict) else str(excerpt_obj or "")
            city_obj = it.get("city_label") or it.get("city") or ""
            city = city_obj.get(l) or city_obj.get("en") or "" if isinstance(city_obj, dict) else str(city_obj or "")

            cat_obj = it.get("category_label") or it.get("category") or ""
            cat = cat_obj.get(l) or cat_obj.get("en") or "" if isinstance(cat_obj, dict) else str(cat_obj or "")

            raw_tags = it.get("tags") or []
            tags = []
            if isinstance(raw_tags, dict):
                raw_tags = raw_tags.get(l) or raw_tags.get("en") or []
            if isinstance(raw_tags, list):
                for t in raw_tags:
                    if isinstance(t, dict):
                        tv = t.get(l) or t.get("en") or ""
                    else:
                        tv = str(t or "")
                    if tv.strip():
                        tags.append(tv.strip())
            if cat.strip() and cat.strip() not in tags:
                tags.insert(0, cat.strip())

            stem = MAPPING.get(raw_slug)
            has_4 = stem and all((ROOT / "js/translations" / x / f"{stem}.json").exists() for x in LANGS)
            href = f"{raw_slug}.html" if (ROOT / l / "blog" / f"{raw_slug}.html").exists() else f"../../blog/{raw_slug}.html"

            hero = it.get("hero_image") or ""
            if not hero and isinstance(it.get("hero_images"), list) and it["hero_images"]:
                h0 = it["hero_images"][0]
                hero = (h0.get("url") or h0.get("src") or "") if isinstance(h0, dict) else str(h0)
            if not hero:
                hero = it.get("city_hero") or ""
            if hero and not hero.startswith(("http://", "https://", "/")):
                hero = "../../" + hero.lstrip("./")

            rt_val = it.get("reading_time")
            if isinstance(rt_val, dict):
                rt_val = rt_val.get(l) or rt_val.get("en") or ""
            date_val = str(it.get("date") or "")
            meta = " · ".join(x for x in (date_val, str(rt_val or "")) if x)

            if city.strip():
                cities_set.add(city.strip())
            for tg in tags:
                tags_set.add(tg)

            records.append({
                "title": title,
                "excerpt": excerpt,
                "city": city.strip(),
                "category": cat.strip(),
                "tags": tags,
                "href": href,
                "hero": hero,
                "meta": meta,
            })

        cities_sorted = sorted(cities_set, key=lambda s: s.lower())
        tags_sorted = sorted(tags_set, key=lambda s: s.lower())

        city_opts = "\n".join(
            f'<option value="{html.escape(c)}">{html.escape(c)}</option>' for c in cities_sorted
        )
        tag_pills = "\n".join(
            f'<button type="button" data-tag="{html.escape(t)}" class="mtm-tag-btn rounded-full border border-sable/40 bg-[#F6F3EB] px-3.5 py-1.5 text-xs font-semibold text-sombre hover:border-vert hover:text-vert transition">{html.escape(t)}</button>'
            for t in tags_sorted
        )

        data_json = _json.dumps(records, ensure_ascii=False).replace("</", r"<\/")
        ui_json = _json.dumps(ui, ensure_ascii=False).replace("</", r"<\/")

        head_tpl = HUB_HEAD.format(lang=l, dir=dir_val, title=f"{ui['title']} ({l.upper()}) — MoroccoTripMap") if "HUB_HEAD" in globals() else f"""<!doctype html>
<html lang="{l}" dir="{dir_val}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{ui['title']} ({l.upper()}) — MoroccoTripMap</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../../css/style.css" />
  __MTM_TAILWIND_CONFIG__
  <link rel="canonical" href="https://contactthenoface-ctrl.github.io/Moroccotripmap/{l}/blog/" />
  <link rel="alternate" hreflang="en" href="https://contactthenoface-ctrl.github.io/Moroccotripmap/en/blog/" />
  <link rel="alternate" hreflang="fr" href="https://contactthenoface-ctrl.github.io/Moroccotripmap/fr/blog/" />
  <link rel="alternate" hreflang="es" href="https://contactthenoface-ctrl.github.io/Moroccotripmap/es/blog/" />
  <link rel="alternate" hreflang="ar" href="https://contactthenoface-ctrl.github.io/Moroccotripmap/ar/blog/" />
  <link rel="alternate" hreflang="x-default" href="https://contactthenoface-ctrl.github.io/Moroccotripmap/en/blog/" />
</head>"""

        header_html = HUB_HEADER.format(lang=l) if "{lang" in HUB_HEADER else HUB_HEADER
        footer_html = HUB_FOOTER.format(lang=l) if "{lang" in HUB_FOOTER else HUB_FOOTER

        page = f"""{head_tpl}
<body class="min-h-screen flex flex-col bg-[#F6F3EB] text-sombre">
  {header_html}
  <main class="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10"><section class="mb-8 rounded-2xl border border-sable/30 bg-white/70 p-4 sm:p-5 shadow-sm space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-12 gap-3">
        <div class="md:col-span-6">
          <input id="mtm-search" type="search" placeholder="{html.escape(ui['search_ph'])}"
            class="w-full rounded-xl border border-sable/40 bg-[#F6F3EB] px-4 py-2.5 text-sm focus:outline-none focus:border-vert" />
        </div>
        <div class="md:col-span-4">
          <select id="mtm-city" class="w-full rounded-xl border border-sable/40 bg-[#F6F3EB] px-3.5 py-2.5 text-sm focus:outline-none focus:border-vert">
            <option value="">{html.escape(ui['all_cities'])}</option>
            {city_opts}
          </select>
        </div>
        <div class="md:col-span-2">
          <button id="mtm-reset" type="button" class="w-full rounded-xl border border-vert/40 bg-vert/10 px-3.5 py-2.5 text-sm font-semibold text-vert hover:bg-vert hover:text-white transition">
            {html.escape(ui['reset'])}
          </button>
        </div>
      </div>
      <div id="mtm-tags" class="flex flex-wrap gap-2">
        <button type="button" data-tag="" class="mtm-tag-btn rounded-full bg-vert px-3.5 py-1.5 text-xs font-semibold text-white transition">
          {html.escape(ui['all_tags'])}
        </button>
        {tag_pills}
      </div>
    </section>

    <div class="mt-3 mb-6 flex items-center justify-end"><p id="mtm-count" class="text-sm opacity-75">{len(records)} {ui['showing']}</p></div>
<div id="mtm-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 lg:gap-8"></div>
    <p id="mtm-empty" class="hidden text-center py-12 text-sm opacity-75">{html.escape(ui['empty'])}</p>
  </main>
  {footer_html}

  <script>
  (function () {{
    const ARTICLES = {data_json};
    const UI = {ui_json};
    const grid = document.getElementById('mtm-grid');
    const empty = document.getElementById('mtm-empty');
    const count = document.getElementById('mtm-count');
    const search = document.getElementById('mtm-search');
    const citySel = document.getElementById('mtm-city');
    const resetBtn = document.getElementById('mtm-reset');
    const tagBtns = Array.from(document.querySelectorAll('.mtm-tag-btn'));
    let activeTag = '';

    const norm = (s) => (s || '').toString().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
    const esc = (s) => (s || '').toString().replace(/[&<>"']/g, (c) => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));

    function paintTags() {{
      tagBtns.forEach((btn) => {{
        const isActive = (btn.dataset.tag || '') === activeTag;
        btn.className = isActive
          ? 'mtm-tag-btn rounded-full bg-vert px-3.5 py-1.5 text-xs font-semibold text-white transition'
          : 'mtm-tag-btn rounded-full border border-sable/40 bg-[#F6F3EB] px-3.5 py-1.5 text-xs font-semibold text-sombre hover:border-vert hover:text-vert transition';
      }});
    }}

    function render() {{
      const q = norm(search && search.value);
      const city = citySel ? citySel.value : '';
      const filtered = ARTICLES.filter((a) => {{
        if (city && a.city !== city) return false;
        if (activeTag) {{
          const tags = Array.isArray(a.tags) ? a.tags : [];
          if (a.category !== activeTag && !tags.includes(activeTag)) return false;
        }}
        if (q) {{
          const hay = norm([a.title, a.excerpt, a.city, a.category, ...(a.tags || [])].join(' '));
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});

      if (count) count.textContent = `${{filtered.length}} / ${{ARTICLES.length}} ${{UI.showing}}`;
      if (empty) empty.classList.toggle('hidden', filtered.length > 0);
      if (!grid) return;

      grid.innerHTML = filtered.map((a) => {{
        const badgeTxt = [a.city, a.category].filter(Boolean).join(' · ');
        const badge = badgeTxt ? `<span class="text-xs uppercase tracking-wide text-vert font-medium">${{esc(badgeTxt)}}</span>` : '';
        const img = a.hero
          ? `<a href="${{esc(a.href)}}" class="block aspect-[16/10] w-full overflow-hidden bg-sable/20"><img src="${{esc(a.hero)}}" alt="${{esc(a.title)}}" loading="lazy" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" onerror="this.closest('a').style.display='none'" /></a>`
          : '';
        const meta = a.meta ? `<p class="text-xs opacity-65 mt-auto pt-2">${{esc(a.meta)}}</p>` : '';
        return `<article class="group rounded-2xl border border-sable/25 bg-[#F6F3EB] overflow-hidden flex flex-col shadow-sm hover:shadow-md transition-shadow">${{img}}<div class="p-5 sm:p-6 flex flex-col gap-2.5 flex-1">${{badge}}<h2 class="text-lg font-semibold leading-snug"><a href="${{esc(a.href)}}" class="hover:text-vert transition-colors">${{esc(a.title)}}</a></h2><p class="text-sm opacity-85 line-clamp-3">${{esc(a.excerpt)}}</p>${{meta}}</div></article>`;
      }}).join('');
    }}

    if (search) search.addEventListener('input', render);
    if (citySel) citySel.addEventListener('change', render);
    tagBtns.forEach((btn) => btn.addEventListener('click', () => {{
      activeTag = btn.dataset.tag || '';
      paintTags();
      render();
    }}));
    if (resetBtn) resetBtn.addEventListener('click', () => {{
      if (search) search.value = '';
      if (citySel) citySel.value = '';
      activeTag = '';
      paintTags();
      render();
    }});

    paintTags();
    render();
  }})();
  </script>

  __MTM_LANG_GUARD__
</html>
"""
        out = ROOT / l / "blog" / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        tw_block = (
            '<script>\n'
            'tailwind.config = {\n'
            '  theme: {\n'
            '    extend: {\n'
            '      colors: { creme: "#F6F3EB", vert: "#185336", sable: "#C29862", sombre: "#1A1A1A" },\n'
            '      borderRadius: { xl: "1rem", "2xl": "1.5rem", "3xl": "2rem" }\n'
            '    }\n'
            '  }\n'
            '};\n'
            '</script>'
        )
        page = page.replace("__MTM_TAILWIND_CONFIG__", tw_block)
        page = page.replace("  __MTM_LANG_GUARD__", "  <script>\n  (function () {\n    const langs = ['en', 'fr', 'es', 'ar'];\n    const cur = langs.find((x) => location.pathname.includes('/' + x + '/blog/')) || 'en';\n    document.addEventListener('click', function (e) {\n      const el = e.target.closest('[data-lang], [data-locale]');\n      if (!el) return;\n      const raw = (el.getAttribute('data-lang') || el.getAttribute('data-locale') || '').toLowerCase().trim();\n      if (langs.includes(raw)) {\n        e.preventDefault();\n        \n        localStorage.setItem('preferred_lang', raw);\n        location.href = location.pathname.replace('/' + cur + '/blog/', '/' + raw + '/blog/');\n      }\n    }, true);\n  })();\n  </script>")
        page = _mtm_finalize_hub(page, l)
        out.write_text(_mtm_normalize_img_paths(page), encoding="utf-8")
    print("Hubs générés pour:", ", ".join(LANGS))
def main():
    items = json.loads((ROOT / "blog/articles.json").read_text(encoding="utf-8"))
    build_hubs(items)
    build_articles(items)

if __name__ == "__main__":
    main()

# --- MTM static hub i18n/drawer hook ---
def _mtm_attach_hub_script():
    from pathlib import Path as _P
    import re as _re
    tag = '<script defer src="../../js/mtm-hub-i18n.js"></script>'
    for _loc in ("en", "fr", "es", "ar"):
        _fp = _P(_loc) / "blog" / "index.html"
        if not _fp.exists():
            continue
        _h = _fp.read_text(encoding="utf-8")
        _h = _re.sub(r'<script data-mtm-i18n-sync="1">.*?</script>', '', _h, flags=_re.S)
        if 'mtm-hub-i18n.js' not in _h:
            if "</body>" in _h:
                _h = _h.replace("</body>", tag + "</body>", 1)
            else:
                _h = _h + tag
            _fp.write_text(_mtm_normalize_img_paths(_h), encoding="utf-8")

if __name__ == "__main__":
    _mtm_attach_hub_script()

# --- MTM native lang menu sync ---
def _mtm_sync_native_lang_menu():
    from pathlib import Path as _P
    import re as _re
    codes = ('en', 'fr', 'es', 'ar')
    sync_js = (
        '<script>(function(){if(window.__mtmHubBadgeSync)return;window.__mtmHubBadgeSync=1;'
        'var hubRe=new RegExp("/(en|fr|es|ar)/blog(/|$)");'
        'var frRe=new RegExp("fran|\\bfr\\b","i");'
        'var esRe=new RegExp("espa|\\bes\\b","i");'
        'var arRe=new RegExp("arab|عرع|العرب|\\bar\\b","i");'
        'var enRe=new RegExp("engl|\\ben\\b","i");'
        'function detectCode(){'
        'var m=location.pathname.match(hubRe);if(m)return m[1];'
        'var d=(document.documentElement.getAttribute("lang")||"").toLowerCase();'
        'return (d==="en"||d==="fr"||d==="es"||d==="ar")?d:"en";}'
        'function setLabel(btn,code){'
        'var upper=code.toUpperCase();'
        'var lbl=document.getElementById("current-lang")||btn.querySelector("[data-mtm-code],[data-lang-label],#current-lang");'
        'if(!lbl){var spans=Array.from(btn.querySelectorAll("span")).filter(function(s){'
        'if(s.id==="current-flag"||s.querySelector("svg"))return false;'
        'var t=(s.textContent||"").trim().toUpperCase();'
        'return /^(EN|FR|ES|AR)$/.test(t)||t.length<=3;});'
        'lbl=spans[spans.length-1]||null;}'
        'if(lbl&&lbl.textContent.trim()!==upper){lbl.textContent=upper;lbl.classList.remove("hidden");return;}'
        'var txtNode=Array.from(btn.childNodes).find(function(n){return n.nodeType===3&&/EN|FR|ES|AR/i.test(n.textContent);});'
        'if(txtNode&&txtNode.textContent.trim()!==upper)txtNode.textContent=" "+upper+" ";}'
        'function applyBadge(){'
        'var code=detectCode();'
        'var btn=document.getElementById("lang-menu-button");'
        'var dd=document.getElementById("lang-menu-dropdown");'
        'if(!btn)return;'
        'var targetSvg=null;'
        'if(dd){var items=dd.querySelectorAll("a,button,[data-lang]");'
        'for(var i=0;i<items.length;i++){var el=items[i];'
        'var s=((el.getAttribute("data-lang")||"")+" "+(el.getAttribute("href")||"")+" "+(el.textContent||"")).toLowerCase();'
        'var ok=(code==="fr"&&frRe.test(s))||(code==="es"&&esRe.test(s))||(code==="ar"&&arRe.test(s))||(code==="en"&&enRe.test(s));'
        'if(ok){targetSvg=el.querySelector("svg");break;}}}'
        'if(targetSvg){var clone=targetSvg.cloneNode(true);'
        'clone.setAttribute("class","w-5 h-3.5 rounded-[2px] object-cover shrink-0");'
        'var curWrap=document.getElementById("current-flag");'
        'if(curWrap){if(!curWrap.querySelector("svg")||curWrap.querySelector("svg").outerHTML!==clone.outerHTML){curWrap.innerHTML="";curWrap.appendChild(clone);}'
        'btn.querySelectorAll("svg").forEach(function(sv){if(!curWrap.contains(sv)&&!sv.closest("[data-chevron]")){var p=sv.parentElement;if(p&&p!==btn&&p.children.length===1)p.remove();else sv.remove();}});}'
        'else{var firstSvg=btn.querySelector("svg");if(firstSvg&&firstSvg.outerHTML!==clone.outerHTML)firstSvg.replaceWith(clone);}}'
        'setLabel(btn,code);'
        'if(document.documentElement.getAttribute("lang")!==code)document.documentElement.setAttribute("lang",code);'
        'var dir=code==="ar"?"rtl":"ltr";'
        'if(document.documentElement.getAttribute("dir")!==dir)document.documentElement.setAttribute("dir",dir);}'
        'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",applyBadge);else applyBadge();'
        'setTimeout(applyBadge,120);setTimeout(applyBadge,500);'
        'if(window.MutationObserver){var obs=new MutationObserver(function(){applyBadge();});'
        'document.addEventListener("DOMContentLoaded",function(){var b=document.getElementById("lang-menu-button");if(b)obs.observe(b,{childList:true,subtree:true,characterData:true});});}'
        '})();</script>'
    )
    nav_js = (
        '<script>(function(){if(window.__mtmHubLangGo)return;window.__mtmHubLangGo=1;'
        'var hubRe=new RegExp("/(en|fr|es|ar)/blog(/|$)");'
        'var frRe=new RegExp("fran|(^|\\b)fr(\\b|$)","i");'
        'var esRe=new RegExp("espa|(^|\\b)es(\\b|$)","i");'
        'var arRe=new RegExp("arab|عرع|العرب|(^|\\b)ar(\\b|$)","i");'
        'var enRe=new RegExp("engl|(^|\\b)en(\\b|$)","i");'
        'function detectLang(el){'
        'var s=((el.getAttribute("data-lang")||el.getAttribute("lang")||"")+" "+'
        '(el.getAttribute("href")||"")+" "+(el.getAttribute("onclick")||"")+" "+'
        '(el.textContent||"")).toLowerCase();'
        'if(frRe.test(s))return"fr";if(esRe.test(s))return"es";'
        'if(arRe.test(s))return"ar";if(enRe.test(s))return"en";return"";}'
        'function hubTarget(code){var p=location.pathname;'
        'return hubRe.test(p)?p.replace(hubRe,"/"+code+"/blog/"):"/Moroccotripmap/"+code+"/blog/";}'
        'document.addEventListener("click",function(e){'
        'var dd=document.getElementById("lang-menu-dropdown");'
        'var btn=e.target.closest&&e.target.closest("#lang-menu-button");'
        'if(btn&&dd){e.preventDefault();e.stopPropagation();if(e.stopImmediatePropagation)e.stopImmediatePropagation();'
        'dd.classList.toggle("hidden");return;}'
        'if(!dd)return;'
        'var item=e.target.closest&&e.target.closest("#lang-menu-dropdown a, #lang-menu-dropdown button, #lang-menu-dropdown [role=menuitem], #lang-menu-dropdown [data-lang]");'
        'if(!item){var c=document.getElementById("lang-menu-container");if(!c||!c.contains(e.target))dd.classList.add("hidden");return;}'
        'var code=detectLang(item);if(!code)return;'
        'e.preventDefault();e.stopPropagation();if(e.stopImmediatePropagation)e.stopImmediatePropagation();'
        'try{localStorage.setItem("preferred_lang",code);localStorage.setItem("mtm_lang",code);}catch(_){}'
        'location.assign(hubTarget(code));}'
        ',true);})();</script>'
    )
    for _loc in codes:
        _fp = _P(_loc) / 'blog' / 'index.html'
        if not _fp.exists():
            continue
        _h = _fp.read_text(encoding='utf-8')
        _h = _re.sub(r'<script>\(function\(\)\{if\(window\.__mtmHubBadgeSync\).*?</script>', '', _h, flags=_re.S)
        _h = _re.sub(r'<script>\(function\(\)\{if\(window\.__mtmHubLangGo\).*?</script>', '', _h, flags=_re.S)
        _h = _re.sub(r'(<span[^>]*id="current-lang"[^>]*>)[^<]*(</span>)', lambda m, c=_loc.upper(): m.group(1) + c + m.group(2), _h, count=1)
        inject = sync_js + nav_js
        _h = _h.replace('</body>', inject + '</body>', 1) if '</body>' in _h else _h + inject
        _fp.write_text(_mtm_normalize_img_paths(_h), encoding="utf-8")
if __name__ == '__main__':
    _mtm_sync_native_lang_menu()

# --- MTM hub footer i18n ---
def _mtm_translate_hub_footers():
    from pathlib import Path as _P
    import re as _re
    maps = {
        'fr': {
            'Discover. Plan. Experience Morocco.': 'D\u00e9couvrir. Planifier. Vivre le Maroc.',
            'The premier tourism directory and cultural travel guide for visitors exploring Morocco.': 'Le guide touristique et culturel de r\u00e9f\u00e9rence pour explorer le Maroc.',
            'Recommended Pages': 'Pages recommand\u00e9es',
            'RECOMMENDED PAGES': 'PAGES RECOMMAND\u00c9ES',
            'Travel Categories': 'Cat\u00e9gories de voyage',
            'TRAVEL CATEGORIES': 'CAT\u00c9GORIES DE VOYAGE',
            'Connect': 'Suivez-nous',
            'CONNECT': 'SUIVEZ-NOUS',
            'Follow our YouTube channel for video travel guides:': 'Suivez notre cha\u00eene YouTube pour nos guides vid\u00e9o :', 'All Destinations ->': 'Toutes les destinations ->',
            'Travel Blog & Tips': 'Blog Voyage & Conseils',
            'Travel Blog &amp; Tips': 'Blog Voyage &amp; Conseils',
            'Authentic Riads & Hotels': 'Riads & H\u00f4tels Authentiques',
            'Authentic Riads &amp; Hotels': 'Riads &amp; H\u00f4tels Authentiques',
            'Moroccan Gastronomy & Food': 'Gastronomie & Cuisine Marocaine',
            'Moroccan Gastronomy &amp; Food': 'Gastronomie &amp; Cuisine Marocaine',
            'Desert Tours & Activities': 'D\u00e9sert & Activit\u00e9s',
            'Desert Tours &amp; Activities': 'D\u00e9sert &amp; Activit\u00e9s',
            'Transport & Rental Cars': 'Transport & Location de Voiture',
            'Transport &amp; Rental Cars': 'Transport &amp; Location de Voiture',
            'Circuits & Itineraries': 'Circuits & Itin\u00e9raires',
            'Circuits &amp; Itineraries': 'Circuits &amp; Itin\u00e9raires',
            'MoroccoTripMap. All rights reserved.': 'MoroccoTripMap. Tous droits r\u00e9serv\u00e9s.',
        },
        'es': {
            'Discover. Plan. Experience Morocco.': 'Descubre. Planifica. Vive Marruecos.',
            'The premier tourism directory and cultural travel guide for visitors exploring Morocco.': 'La gu\u00eda tur\u00edstica y cultural de referencia para recorrer Marruecos.',
            'Recommended Pages': 'P\u00e1ginas recomendadas',
            'RECOMMENDED PAGES': 'P\u00c1GINAS RECOMENDADAS',
            'Travel Categories': 'Categor\u00edas de viaje',
            'TRAVEL CATEGORIES': 'CATEGOR\u00cdAS DE VIAJE',
            'Connect': 'Conecta',
            'CONNECT': 'CONECTA',
            'Follow our YouTube channel for video travel guides:': 'Sigue nuestro canal de YouTube para gu\u00edas en v\u00eddeo:', 'All Destinations ->': 'Todos los destinos ->',
            'Travel Blog & Tips': 'Blog de Viajes y Consejos',
            'Travel Blog &amp; Tips': 'Blog de Viajes y Consejos',
            'Authentic Riads & Hotels': 'Riads y Hoteles Aut\u00e9nticos',
            'Authentic Riads &amp; Hotels': 'Riads y Hoteles Aut\u00e9nticos',
            'Moroccan Gastronomy & Food': 'Gastronom\u00eda y Cocina Marroqu\u00ed',
            'Moroccan Gastronomy &amp; Food': 'Gastronom\u00eda y Cocina Marroqu\u00ed',
            'Desert Tours & Activities': 'Desierto y Actividades',
            'Desert Tours &amp; Activities': 'Desierto y Actividades',
            'Transport & Rental Cars': 'Transporte y Alquiler de Coches',
            'Transport &amp; Rental Cars': 'Transporte y Alquiler de Coches',
            'Circuits & Itineraries': 'Circuitos e Itinerarios',
            'Circuits &amp; Itineraries': 'Circuitos e Itinerarios',
            'MoroccoTripMap. All rights reserved.': 'MoroccoTripMap. Todos los derechos reservados.',
        },
        'ar': {
            'Discover. Plan. Experience Morocco.': '\u0627\u0643\u062a\u0634\u0641. \u062e\u0637\u0637. \u0639\u0634 \u062a\u062c\u0631\u0628\u0629 \u0627\u0644\u0645\u063a\u0631\u0628.',
            'The premier tourism directory and cultural travel guide for visitors exploring Morocco.': '\u0627\u0644\u062f\u0644\u064a\u0644 \u0627\u0644\u0633\u064a\u0627\u062d\u064a \u0648\u0627\u0644\u062b\u0642\u0627\u0641\u064a \u0627\u0644\u0634\u0627\u0645\u0644 \u0644\u0627\u0633\u062a\u0643\u0634\u0627\u0641 \u0627\u0644\u0645\u063a\u0631\u0628.',
            'Recommended Pages': '\u0635\u0641\u062d\u0627\u062a \u0645\u0642\u062a\u0631\u062d\u0629',
            'RECOMMENDED PAGES': '\u0635\u0641\u062d\u0627\u062a \u0645\u0642\u062a\u0631\u062d\u0629',
            'Travel Categories': '\u062a\u0635\u0646\u064a\u0641\u0627\u062a \u0627\u0644\u0633\u0641\u0631',
            'TRAVEL CATEGORIES': '\u062a\u0635\u0646\u064a\u0641\u0627\u062a \u0627\u0644\u0633\u0641\u0631',
            'Connect': '\u062a\u0648\u0627\u0635\u0644 \u0645\u0639\u0646\u0627',
            'CONNECT': '\u062a\u0648\u0627\u0635\u0644 \u0645\u0639\u0646\u0627',
            'Follow our YouTube channel for video travel guides:': '\u062a\u0627\u0628\u0639 \u0642\u0646\u0627\u062a\u0646\u0627 \u0639\u0644\u0649 \u064a\u0648\u062a\u064a\u0648\u0628 \u0644\u0623\u062f\u0644\u0629 \u0627\u0644\u0633\u0641\u0631 \u0627\u0644\u0645\u0635\u0648\u0631\u0629:',
            'All Destinations ->': '\u062c\u0645\u064a\u0639 \u0627\u0644\u0648\u062c\u0647\u0627\u062a ->',
            'Travel Blog & Tips': '\u0645\u062f\u0648\u0646\u0629 \u0627\u0644\u0633\u0641\u0631 \u0648\u0627\u0644\u0646\u0635\u0627\u0626\u062d',
            'Travel Blog &amp; Tips': '\u0645\u062f\u0648\u0646\u0629 \u0627\u0644\u0633\u0641\u0631 \u0648\u0627\u0644\u0646\u0635\u0627\u0626\u062d',
            'Authentic Riads & Hotels': '\u0631\u064a\u0627\u0636 \u0648\u0641\u0646\u0627\u062f\u0642 \u0623\u0635\u064a\u0644\u0629',
            'Authentic Riads &amp; Hotels': '\u0631\u064a\u0627\u0636 \u0648\u0641\u0646\u0627\u062f\u0642 \u0623\u0635\u064a\u0644\u0629',
            'Moroccan Gastronomy & Food': '\u0627\u0644\u0645\u0637\u0628\u062e \u0627\u0644\u0645\u063a\u0631\u0628\u064a \u0648\u0641\u0646 \u0627\u0644\u0637\u0647\u064a',
            'Moroccan Gastronomy &amp; Food': '\u0627\u0644\u0645\u0637\u0628\u062e \u0627\u0644\u0645\u063a\u0631\u0628\u064a \u0648\u0641\u0646 \u0627\u0644\u0637\u0647\u064a',
            'Desert Tours & Activities': '\u0631\u062d\u0644\u0627\u062a \u0627\u0644\u0635\u062d\u0631\u0627\u0621 \u0648\u0627\u0644\u0623\u0646\u0634\u0637\u0629',
            'Desert Tours &amp; Activities': '\u0631\u062d\u0644\u0627\u062a \u0627\u0644\u0635\u062d\u0631\u0627\u0621 \u0648\u0627\u0644\u0623\u0646\u0634\u0637\u0629',
            'Transport & Rental Cars': '\u0627\u0644\u0646\u0642\u0644 \u0648\u0643\u0631\u0627\u0621 \u0627\u0644\u0633\u064a\u0627\u0631\u0627\u062a',
            'Transport &amp; Rental Cars': '\u0627\u0644\u0646\u0642\u0644 \u0648\u0643\u0631\u0627\u0621 \u0627\u0644\u0633\u064a\u0627\u0631\u0627\u062a',
            'Circuits & Itineraries': '\u0645\u0633\u0627\u0631\u0627\u062a \u0648\u062c\u0648\u0644\u0627\u062a',
            'Circuits &amp; Itineraries': '\u0645\u0633\u0627\u0631\u0627\u062a \u0648\u062c\u0648\u0644\u0627\u062a',
            'MoroccoTripMap. All rights reserved.': 'MoroccoTripMap. \u062c\u0645\u064a\u0639 \u0627\u0644\u062d\u0642\u0648\u0642 \u0645\u062d\u0641\u0648\u0638\u0629.',
        },
    }
    breadcrumb = {
        'fr': ('Accueil', 'Blog'),
        'es': ('Inicio', 'Blog'),
        'ar': ('\u0627\u0644\u0631\u0626\u064a\u0633\u064a\u0629', '\u0627\u0644\u0645\u062f\u0648\u0646\u0629'),
    }
    city_words = {
        'fr': {'Travel Guide': 'Guide de', 'Wild Coast': 'C\u00f4te Sauvage', 'Silver City': "Ville d'Argent", 'Sun & Beach': 'Soleil & Plage', 'Blue Pearl': 'Perle Bleue', 'Guide': 'Guide'},
        'es': {'Travel Guide': 'Gu\u00eda de', 'Wild Coast': 'Costa Salvaje', 'Silver City': 'Ciudad de la Plata', 'Sun & Beach': 'Sol y Playa', 'Blue Pearl': 'Perla Azul', 'Guide': 'Gu\u00eda'},
        'ar': {'Travel Guide': '\u062f\u0644\u064a\u0644', 'Wild Coast': '\u0633\u0627\u062d\u0644', 'Silver City': '\u0645\u062f\u064a\u0646\u0629 \u0627\u0644\u0641\u0636\u0629', 'Sun & Beach': '\u0634\u0627\u0637\u0626 \u0648', 'Blue Pearl': '\u0627\u0644\u062c\u0648\u0647\u0631\u0629 \u0627\u0644\u0632\u0631\u0642\u0627\u0621', 'Guide': '\u062f\u0644\u064a\u0644'},
    }
    for loc, dic in maps.items():
        fp = _P(loc) / 'blog' / 'index.html'
        if not fp.exists():
            continue
        html = fp.read_text(encoding='utf-8')
        home_lbl, blog_lbl = breadcrumb[loc]
        def _tr_nav(m):
            seg = m.group(0)
            seg = _re.sub(r'(<a\b[^>]*>)\s*Home\s*(</a>)', lambda x: x.group(1) + home_lbl + x.group(2), seg, flags=_re.I)
            seg = _re.sub(r'(>)\s*BLOG\s*(<)', lambda x: x.group(1) + blog_lbl + x.group(2), seg, flags=_re.I)
            return seg
        html = _re.sub(r'<nav\b[^>]*aria-label="Breadcrumb"[^>]*>.*?</nav>', _tr_nav, html, count=1, flags=_re.S | _re.I)
        def _tr_footer(m):
            seg = m.group(0)
            for k, v in dic.items():
                seg = seg.replace(k, v)
            def _city_sub(cm):
                city, suffix = cm.group(1).strip(), cm.group(2).strip()
                cw = city_words[loc]
                if loc == 'ar':
                    return '>' + cw.get(suffix, suffix) + ' ' + city + '<'
                if suffix == 'Travel Guide':
                    return '>' + cw[suffix] + ' ' + city + '<'
                return '>' + city + ' \u2014 ' + cw.get(suffix, suffix) + '<'
            seg = _re.sub(r'>([A-Za-zÀ-ÿ -]+?)\s+(Travel Guide|Wild Coast|Silver City|Sun & Beach|Blue Pearl|Guide)<', _city_sub, seg)
            return seg
        html = _re.sub(r'<footer\b[^>]*>.*?</footer>', _tr_footer, html, count=1, flags=_re.S)
        fp.write_text(_mtm_normalize_img_paths(html), encoding="utf-8")

if __name__ == '__main__':
    _mtm_translate_hub_footers()

# --- MTM hub footer cities i18n ---
def _mtm_translate_hub_footer_cities():
    from pathlib import Path as _P
    import re as _re
    cities = {
        'Marrakech': {'fr': 'Marrakech', 'es': 'Marrakech', 'ar': '\u0645\u0631\u0627\u0643\u0634'},
        'Fes':       {'fr': 'F\u00e8s',       'es': 'Fez',       'ar': '\u0641\u0627\u0633'},
        'Azilal':    {'fr': 'Azilal',    'es': 'Azilal',    'ar': '\u0623\u0632\u064a\u0644\u0627\u0644'},
        'Sidi Ifni': {'fr': 'Sidi Ifni', 'es': 'Sidi Ifni', 'ar': '\u0633\u064a\u062f\u064a \u0625\u0641\u0646\u064a'},
        'Tiznit':    {'fr': 'Tiznit',    'es': 'Tiznit',    'ar': '\u062a\u064a\u0632\u0646\u064a\u062a'},
        'Agadir':    {'fr': 'Agadir',    'es': 'Agadir',    'ar': '\u0623\u0643\u0627\u062f\u064a\u0631'},
        'Chefchaouen': {'fr': 'Chefchaouen', 'es': 'Chefchaouen', 'ar': '\u0634\u0641\u0634\u0627\u0648\u0646'},
        'Casablanca': {'fr': 'Casablanca', 'es': 'Casablanca', 'ar': '\u0627\u0644\u062f\u0627\u0631 \u0627\u0644\u0628\u064a\u0636\u0627\u0621'},
    }
    all_dest = {
        'fr': 'Toutes les destinations \u2192',
        'es': 'Todos los destinos \u2192',
        'ar': '\u062c\u0645\u064a\u0639 \u0627\u0644\u0648\u062c\u0647\u0627\u062a \u2190',
    }
    labels = {
        'fr': {'guide': 'Guide de', 'coast': 'C\u00f4te Sauvage', 'silver': "Ville d'Argent", 'beach': 'Soleil & Plage', 'pearl': 'Perle Bleue'},
        'es': {'guide': 'Gu\u00eda de', 'coast': 'Costa Salvaje', 'silver': 'Ciudad de la Plata', 'beach': 'Sol y Playa', 'pearl': 'Perla Azul'},
        'ar': {'guide': '\u062f\u0644\u064a\u0644', 'coast': '\u0633\u0627\u062d\u0644', 'silver': '\u0645\u062f\u064a\u0646\u0629 \u0627\u0644\u0641\u0636\u0629', 'beach': '\u0634\u0627\u0637\u0626', 'pearl': '\u0627\u0644\u062c\u0648\u0647\u0631\u0629 \u0627\u0644\u0632\u0631\u0642\u0627\u0621'},
    }
    city_pat = '|'.join(_re.escape(k) for k in cities)
    for loc in ('fr', 'es', 'ar'):
        fp = _P(loc) / 'blog' / 'index.html'
        if not fp.exists():
            continue
        html = fp.read_text(encoding='utf-8')
        def _tr_footer(m):
            seg = m.group(0)
            seg = _re.sub(r'(?:All Destinations\s*(?:->|\u2192)|->\s*All Destinations)', all_dest[loc], seg)
            def _sub_link(lm):
                open_tag, txt, close_tag = lm.group(1), lm.group(2).strip(), lm.group(3)
                cm = _re.search(rf'({city_pat})', txt)
                if not cm:
                    return lm.group(0)
                en_city = cm.group(1)
                c_loc = cities[en_city][loc]
                lb = labels[loc]
                low = txt.lower()
                if 'wild coast' in low or '\u0633\u0627\u062d\u0644' in txt:
                    new_txt = f"{c_loc} \u2014 {lb['coast']}" if loc != 'ar' else f"{lb['coast']} {c_loc}"
                elif 'silver city' in low or '\u0645\u062f\u064a\u0646\u0629 \u0627\u0644\u0641\u0636\u0629' in txt:
                    new_txt = f"{c_loc} \u2014 {lb['silver']}" if loc != 'ar' else f"{lb['silver']} {c_loc}"
                elif 'sun & beach' in low or 'sun &amp; beach' in low or '\u0634\u0627\u0637\u0626' in txt:
                    new_txt = f"{c_loc} \u2014 {lb['beach']}" if loc != 'ar' else f"{lb['beach']} {c_loc}"
                elif 'blue pearl' in low or '\u0627\u0644\u062c\u0648\u0647\u0631\u0629 \u0627\u0644\u0632\u0631\u0642\u0627\u0621' in txt:
                    new_txt = f"{c_loc} \u2014 {lb['pearl']}" if loc != 'ar' else f"{lb['pearl']} {c_loc}"
                else:
                    new_txt = f"{lb['guide']} {c_loc}"
                return open_tag + new_txt + close_tag
            seg = _re.sub(r'(<a\b[^>]*>)(.*?)(</a>)', _sub_link, seg, flags=_re.S | _re.I)
            return seg
        html = _re.sub(r'<footer\b[^>]*>.*?</footer>', _tr_footer, html, count=1, flags=_re.S)
        fp.write_text(_mtm_normalize_img_paths(html), encoding="utf-8")

if __name__ == '__main__':
    _mtm_translate_hub_footer_cities()

# --- MTM hub filter topic i18n ---
def _mtm_translate_hub_filter_topics():
    from pathlib import Path as _P
    import re as _re
    labels = {
        'fr': 'Guides de voyage',
        'es': 'Gu\u00edas de viaje',
        'ar': '\u0623\u062f\u0644\u0629 \u0627\u0644\u0633\u0641\u0631',
    }
    for loc, lbl in labels.items():
        fp = _P(loc) / 'blog' / 'index.html'
        if not fp.exists():
            continue
        html = fp.read_text(encoding='utf-8')
        html = _re.sub(
            r'(<(?:button|a|span)\b[^>]*data-topic=["\']travel-guides["\'][^>]*>)\s*travel-guides\s*(</(?:button|a|span)>)',
            lambda m, v=lbl: m.group(1) + v + m.group(2),
            html,
            flags=_re.I,
        )
        html = _re.sub(
            r'(>)\s*travel-guides\s*(<)',
            lambda m, v=lbl: m.group(1) + v + m.group(2),
            html,
            flags=_re.I,
        )
        hook_js = (
            '<script>(function(){if(window.__mtmHubTopicTr)return;window.__mtmHubTopicTr=1;'
            f'var lbl={lbl!r};'
            'function fix(){var els=document.querySelectorAll("button,a,span,option");'
            'for(var i=0;i<els.length;i++){var el=els[i];'
            'if(el.children&&el.children.length)continue;'
            'var t=(el.textContent||"").trim().toLowerCase();'
            'if(t==="travel-guides"||t==="travel guides")el.textContent=lbl;}}'
            'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",fix);else fix();'
            'setTimeout(fix,150);setTimeout(fix,600);'
            'if(window.MutationObserver){new MutationObserver(fix).observe(document.body||{},{childList:true,subtree:true});}'
            '})();</script>'
        )
        html = _re.sub(r'<script>\(function\(\)\{if\(window\.__mtmHubTopicTr\).*?</script>', '', html, flags=_re.S)
        html = html.replace('</body>', hook_js + '</body>', 1) if '</body>' in html else html + hook_js
        fp.write_text(_mtm_normalize_img_paths(html), encoding="utf-8")

if __name__ == '__main__':
    _mtm_translate_hub_filter_topics()

# --- MTM hub card topic i18n ---
def _mtm_translate_hub_card_topics():
    from pathlib import Path as _P
    import json as _json
    import re as _re
    topic_maps = {
        'fr': {
            'travel-guides': 'Guides de voyage',
            'city-guides': 'Guides villes',
            'city-comparison': 'Comparatif villes',
            '3-day-itinerary': 'Itin\u00e9raire 3 jours',
            'first-timer-guide': 'Premi\u00e8re visite',
            'food-gastronomy': 'Gastronomie',
            'gardens-walks': 'Jardins & balades',
            'palaces-museums': 'Palais & mus\u00e9es',
            'nature-hiking': 'Nature & randonn\u00e9e',
            'markets-shopping': 'Souks & shopping',
            'seasonal-guide': 'Guide saisonnier',
        },
        'es': {
            'travel-guides': 'Gu\u00edas de viaje',
            'city-guides': 'Gu\u00edas de ciudades',
            'city-comparison': 'Comparativa de ciudades',
            '3-day-itinerary': 'Itinerario de 3 d\u00edas',
            'first-timer-guide': 'Primera visita',
            'food-gastronomy': 'Gastronom\u00eda',
            'gardens-walks': 'Jardines y paseos',
            'palaces-museums': 'Palacios y museos',
            'nature-hiking': 'Naturaleza y senderismo',
            'markets-shopping': 'Zocos y compras',
            'seasonal-guide': 'Gu\u00eda de temporada',
        },
        'ar': {
            'travel-guides': '\u0623\u062f\u0644\u0629 \u0627\u0644\u0633\u0641\u0631',
            'city-guides': '\u0623\u062f\u0644\u0629 \u0627\u0644\u0645\u062f\u0646',
            'city-comparison': '\u0645\u0642\u0627\u0631\u0646\u0629 \u0627\u0644\u0645\u062f\u0646',
            '3-day-itinerary': '\u0628\u0631\u0646\u0627\u0645\u062c 3 \u0623\u064a\u0627\u0645',
            'first-timer-guide': '\u0627\u0644\u0632\u064a\u0627\u0631\u0629 \u0627\u0644\u0623\u0648\u0644\u0649',
            'food-gastronomy': '\u0627\u0644\u0645\u0637\u0628\u062e \u0627\u0644\u0645\u063a\u0631\u0628\u064a',
            'gardens-walks': '\u0627\u0644\u062d\u062f\u0627\u0626\u0642 \u0648\u0627\u0644\u062a\u0646\u0632\u0647',
            'palaces-museums': '\u0627\u0644\u0642\u0635\u0648\u0631 \u0648\u0627\u0644\u0645\u062a\u0627\u062d\u0641',
            'nature-hiking': '\u0627\u0644\u0637\u0628\u064a\u0639\u0629 \u0648\u0627\u0644\u0645\u0634\u064a \u0627\u0644\u062c\u0628\u0644\u064a',
            'markets-shopping': '\u0627\u0644\u0623\u0633\u0648\u0627\u0642 \u0648\u0627\u0644\u062a\u0633\u0648\u0642',
            'seasonal-guide': '\u062f\u0644\u064a\u0644 \u0627\u0644\u0645\u0648\u0627\u0633\u0645',
        },
    }
    for loc, tmap in topic_maps.items():
        fp = _P(loc) / 'blog' / 'index.html'
        if not fp.exists():
            continue
        html = fp.read_text(encoding='utf-8')
        for slug, lbl in tmap.items():
            pat = _re.compile(r'(>)(\s*)' + _re.escape(slug) + r'(\s*(?:&middot;|\u00b7|<))', _re.I)
            html = pat.sub(lambda m, v=lbl: m.group(1) + m.group(2) + v + m.group(3), html)
        map_json = _json.dumps(tmap, ensure_ascii=False)
        hook_js = (
            '<script>(function(){if(window.__mtmHubCardTopicTr)return;window.__mtmHubCardTopicTr=1;'
            f'var M={map_json};'
            'function norm(s){return(s||"").trim().toLowerCase().split(" ").join("-").split("_").join("-");}'
            'function fix(){var els=document.querySelectorAll("button,a,span,div,p");'
            'for(var i=0;i<els.length;i++){var el=els[i];'
            'if(el.children&&el.children.length)continue;'
            'var raw=el.textContent||"";var k=norm(raw);'
            'if(M[k]&&raw.trim()!==M[k]){el.textContent=M[k];continue;}'
            'var parts=raw.split(/(\u00b7|&middot;)/);'
            'if(parts.length>1){var ch=false;for(var j=0;j<parts.length;j++){var pk=norm(parts[j]);if(M[pk]){parts[j]=" "+M[pk]+" ";ch=true;}}'
            'if(ch)el.textContent=parts.join("").trim();}}}'
            'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",fix);else fix();'
            'setTimeout(fix,150);setTimeout(fix,600);setTimeout(fix,1500);'
            'if(window.MutationObserver){new MutationObserver(fix).observe(document.body||{},{childList:true,subtree:true});}'
            '})();</script>'
        )
        html = _re.sub(r'<script>\(function\(\)\{if\(window\.__mtmHubCardTopicTr\).*?</script>', '', html, flags=_re.S)
        html = html.replace('</body>', hook_js + '</body>', 1) if '</body>' in html else html + hook_js
        fp.write_text(_mtm_normalize_img_paths(html), encoding="utf-8")

if __name__ == '__main__':
    _mtm_translate_hub_card_topics()

# --- MTM article summary & hero fallback ---
def _mtm_fix_article_summaries_and_hero():
    return
    from pathlib import Path as _P
    import re as _re
    for loc in ('en', 'fr', 'es', 'ar'):
        bdir = _P(loc) / 'blog'
        if not bdir.exists():
            continue
        for fp in bdir.glob('*.html'):
            if fp.name == 'index.html':
                continue
            h = fp.read_text(encoding='utf-8', errors='ignore')
            # Remplacer les summary cassés par le texte du premier paragraphe/titre ou un libellé propre
            def _fix_sum(m):
                inner = _re.sub(r'<[^>]+>', '', m.group(1)).strip()
                if not inner or 'c.title' in inner or inner.startswith('+'):
                    lbl = {'fr': 'Voir les détails', 'es': 'Ver detalles', 'ar': '\u0639\u0631\u0636 \u0627\u0644\u0645\u0639\u0644\u0648\u0645\u0627\u062a'}.get(loc, 'View answer')
                    return f'<summary{m.group(0)[8:m.group(0).find(">")+1]}>{lbl}</summary>'
                return m.group(0)
            def _safe_fix_sum(m):
            tag = m.group(1)
            if "data-focus-arrow" in m.group(0) or "c.title" in m.group(0) or "b[0]" in m.group(0):
                return m.group(0)
            return _fix_sum(m)
        h = _re.sub(r'(<summary\b[^>]*>)(.*?)</summary>', _safe_fix_sum, h, flags=_re.S | _re.I)
            # Fallback si un img hero .webp n'existe pas sur disque
            def _fix_img(im):
                full, src_rel = im.group(0), im.group(1)
                disk = _P(src_rel.replace('../../', ''))
                if disk.exists():
                    return full
                city_dir = disk.parent
                fallback = None
                if city_dir.exists():
                    cand = sorted(city_dir.glob('*-hero.webp')) or sorted(city_dir.glob('*.webp'))
                    if cand:
                        fallback = '../../' + cand[0].as_posix()
                if not fallback:
                    fallback = '/Moroccotripmap/images/hero.webp'
                return full.replace(src_rel, fallback, 1)
            h = _re.sub(r'<img\b[^>]*src="(\.\./\.\./images/[^"]+\.webp)"[^>]*>', _fix_img, h)
            fp.write_text(_mtm_normalize_img_paths(h), encoding="utf-8")
if __name__ == '__main__':
    _mtm_fix_article_summaries_and_hero()

# --- MTM article hero & faq.a6 fix ---
def _mtm_fix_article_hero_and_faq():
    from pathlib import Path as _P
    import re as _re
    for loc in ('en', 'fr', 'es', 'ar'):
        bdir = _P(loc) / 'blog'
        if not bdir.exists():
            continue
        for fp in bdir.glob('*.html'):
            if fp.name == 'index.html':
                continue
            h = fp.read_text(encoding='utf-8', errors='ignore')
            def _fix_hero(m):
                tag = m.group(0)
                tm = _re.search(r'data-topic-hero=["\']([^"\']+)["\']', tag)
                if tm:
                    cand = tm.group(1)
                    disk = _P(cand.replace('../../', ''))
                    if disk.exists():
                        tag = _re.sub(r'(\s)src=["\'][^"\']+["\']', rf'\1src="{cand}"', tag, count=1)
                        tag = _re.sub(r'(\s)data-city-hero=["\'][^"\']+["\']', rf'\1data-city-hero="{cand}"', tag, count=1)
                        return tag
                return tag
            h = _re.sub(r'<img\b[^>]*id=["\']article-hero-img["\'][^>]*>', _fix_hero, h)
            h = _re.sub(r'(jemaa[^<]*</a>)\s*(<a[^>]*riads[^>]*>)', r'\1 &middot; \2', h, flags=_re.I)
            h = h.replace('Jemaa-El-fnaariads', 'Jemaa el-Fnaa &middot; Riads')
            h = h.replace("fetch('../js/translations/'", "fetch('../../js/translations/'")
            fp.write_text(_mtm_normalize_img_paths(h), encoding="utf-8")
if __name__ == '__main__':
    _mtm_fix_article_hero_and_faq()

# --- MTM final hero sync ---
def _mtm_final_hero_sync():
    from pathlib import Path as _P
    import re as _re
    img_re = _re.compile(r'<img\b[^>]*>', _re.I)
    for loc in ('en', 'fr', 'es', 'ar'):
        bdir = _P(loc) / 'blog'
        if not bdir.exists():
            continue
        for fp in bdir.glob('*.html'):
            if fp.name == 'index.html':
                continue
            h = fp.read_text(encoding='utf-8', errors='ignore')
            def _sync(m):
                tag = m.group(0)
                if 'id="article-hero-img"' not in tag and "id='article-hero-img'" not in tag:
                    return tag
                cands = []
                for pat in (r'data-topic-hero=["\']([^"\']+)["\']', r"this\.src=['\"]([^'\"]+)['\"]"):
                    mm = _re.search(pat, tag)
                    if mm:
                        cands.append(mm.group(1))
                cand = next((c for c in cands if _P(c.replace('../../', '')).exists()), None)
                if not cand:
                    return tag
                tag = _re.sub(r'data-topic-hero=["\'][^"\']*["\']', f'data-topic-hero="{cand}"', tag)
                tag = _re.sub(r'data-city-hero=["\'][^"\']*["\']', f'data-city-hero="{cand}"', tag)
                tag = _re.sub(r'(\s)src=["\'][^"\']*["\']', lambda x: x.group(1) + f'src="{cand}"', tag, count=1)
                return tag
            h2 = img_re.sub(_sync, h)
            if h2 != h:
                fp.write_text(_mtm_normalize_img_paths(h2), encoding="utf-8")

_mtm_final_hero_sync()

# --- MTM root images normalizer ---
def _mtm_normalize_article_images():
    from pathlib import Path as _P
    import re as _re
    bad_prefix = _re.compile(r'(?:\.\./)*(?:en|fr|es|ar)/images/')
    for loc in ('en', 'fr', 'es', 'ar'):
        bdir = _P(loc) / 'blog'
        if not bdir.exists():
            continue
        for fp in bdir.glob('*.html'):
            h = fp.read_text(encoding='utf-8', errors='ignore')
            h2 = bad_prefix.sub('/Moroccotripmap/images/', h)
            h2 = _re.sub(r'(src|data-city-hero|data-topic-hero)=(["\'])\./images/', r'\1=\2/Moroccotripmap/images/', h2)
            h2 = _re.sub(r'(["\'])(?:/?(?:en|fr|es|ar)/)?images/([a-zA-Z0-9_/-]+\.webp)', lambda m: m.group(1) + '/Moroccotripmap/images/' + m.group(2) if _P('images/' + m.group(2)).exists() else m.group(0), h2)
            if h2 != h:
                fp.write_text(_mtm_normalize_img_paths(h2), encoding="utf-8")
_mtm_normalize_article_images()




def _mtm_sync_hub_navs():
    import re as _re
    from pathlib import Path as _P
    labels_map = {
        "ar": {"nav.home": "الرئيسية", "nav.destinations": "المدن والوجهات", "nav.categories": "الفئات", "nav.cat_stays": "الإقامة والرياض", "nav.cat_gastronomy": "المطبخ المغربي", "nav.cat_experiences": "التجارب والأنشطة", "nav.cat_museums": "المآثر والمتاحف", "nav.cat_transport": "النقل والكراء", "nav.cat_itineraries": "البرامج والمسارات", "nav.cat_guides": "أدلة السفر", "nav.history": "تاريخ المغرب", "nav.blog": "المدونة", "nav.contact": "اتصل بنا", "lang": "اللغة"},
        "fr": {"nav.home": "Accueil", "nav.destinations": "Destinations", "nav.categories": "Catégories", "nav.cat_stays": "Riads & Hébergements", "nav.cat_gastronomy": "Gastronomie", "nav.cat_experiences": "Expériences", "nav.cat_museums": "Monuments & Musées", "nav.cat_transport": "Transport & Location", "nav.cat_itineraries": "Itinéraires", "nav.cat_guides": "Guides de voyage", "nav.history": "Histoire du Maroc", "nav.blog": "Blog", "nav.contact": "Contact", "lang": "Langue"},
        "es": {"nav.home": "Inicio", "nav.destinations": "Destinos", "nav.categories": "Categorías", "nav.cat_stays": "Riads y Alojamientos", "nav.cat_gastronomy": "Gastronomía", "nav.cat_experiences": "Experiencias", "nav.cat_museums": "Monumentos y Museos", "nav.cat_transport": "Transporte y Alquiler", "nav.cat_itineraries": "Itinerarios", "nav.cat_guides": "Guías de viaje", "nav.history": "Historia de Marruecos", "nav.blog": "Blog", "nav.contact": "Contacto", "lang": "Idioma"},
        "en": {"nav.home": "Home", "nav.destinations": "Destinations", "nav.categories": "Categories", "nav.cat_stays": "Stays & Riads", "nav.cat_gastronomy": "Gastronomy", "nav.cat_experiences": "Experiences", "nav.cat_museums": "Monuments & Museums", "nav.cat_transport": "Transport & Rental", "nav.cat_itineraries": "Itineraries", "nav.cat_guides": "Travel Guides", "nav.history": "History of Morocco", "nav.blog": "Blog", "nav.contact": "Contact", "lang": "Language"},
    }
    for loc, labels in labels_map.items():
        fp = _P(loc) / "blog" / "index.html"
        if not fp.exists():
            continue
        html = fp.read_text(encoding="utf-8", errors="ignore")
        for k, v in labels.items():
            if k == "lang":
                continue
            html = _re.sub(rf'(<[^>]*data-i18n="{_re.escape(k)}"[^>]*>)[^<]*(</[^>]+>)', rf'\g<1>{v}\2', html)
        html = _re.sub(r'(<span[^>]*data-i18n="mobile_menu\.language_title"[^>]*>)[^<]*(</span>)', rf'\g<1>{labels["lang"]}\2', html)
        nav_m = _re.search(r'(<nav\b[^>]*hidden md:flex[^>]*>)(.*?)(</nav>)', html, flags=_re.S | _re.I)
        if nav_m and 'data-i18n="nav.home"' not in nav_m.group(2):
            home_link = f'\n        <a class="hover:text-vert transition" href="../../index.html" data-i18n="nav.home">{labels["nav.home"]}</a>'
            nav_open = _re.sub(r'class="([^"]*)"', lambda m: f'class="{m.group(1)} flex-row-reverse"', nav_m.group(1), count=1) if loc == "ar" else nav_m.group(1)
            html = html[:nav_m.start()] + nav_open + home_link + nav_m.group(2) + nav_m.group(3) + html[nav_m.end():]
        fp.write_text(html, encoding="utf-8")

_mtm_sync_hub_navs()
