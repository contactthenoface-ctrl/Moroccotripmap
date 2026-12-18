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
            page = inject_i18n_html(base_html, t_data)
            seo_desc = get_by_path(t_data, f"{stem}.seo.description")
            if isinstance(seo_desc, str) and seo_desc.strip():
                import re as _re_seo, html as _html_seo
                page = _re_seo.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")', rf'\1{_html_seo.escape(seo_desc)}\2', page, count=1)
            page = set_seo_tags(page, l, alternates[l], alternates)
            out_path = ROOT / l / "blog" / f"{raw_slug}.html"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(page, encoding="utf-8")
            generated += 1

    print(f"Articles générés: {generated} | Ignorés (incomplets): {len(skipped)} -> {skipped}")

# --- HUB_SHELL_INJECTED ---
HUB_TW_CONFIG = "<script>\n    tailwind.config = {\n      theme: {\n        extend: {\n          colors: {\n            creme: '#F9F6F0',\n            vert: '#185336',\n            sable: '#C29B62',\n            sombre: '#1A1A1A',\n          },\n          borderRadius: {\n            'xl': '1rem',\n            '2xl': '1.5rem',\n            '3xl': '2rem',\n          }\n        }\n      }\n    }\n  </script>"
HUB_HEADER = '<header class="sticky top-0 z-50 bg-creme/90 backdrop-blur-md border-b border-sable/10 transition-all">\n    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">\n      <a class="flex items-center gap-3 group shrink-0" href="../../index.html">\n        <img alt="MoroccoTripMap Logo" class="h-12 sm:h-14 w-auto object-contain" onerror="this.onerror=null; this.src=\'../../images/logo.webp\';" src="../../images/logo.webp" />\n      </a>\n\n      <nav class="hidden md:flex items-center gap-6 lg:gap-8 text-base font-medium text-sombre/80">\n        <a class="hover:text-vert transition" href="../../destinations.html" data-i18n="nav.destinations">Destinations</a>\n        <div class="relative inline-block text-left" id="categories-menu-container">\n          <button onclick="document.getElementById(\'categories-menu-dropdown\').classList.toggle(\'hidden\')" class="flex items-center gap-1.5 hover:text-vert transition" type="button">\n            <span data-i18n="nav.categories">Categories</span>\n            <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>\n          </button>\n          <div id="categories-menu-dropdown" class="hidden absolute left-0 mt-3 w-56 bg-white border border-sable/20 rounded-xl shadow-lg z-50 overflow-hidden py-1">\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme hover:text-vert transition" href="../../riads/index.html" data-i18n="nav.cat_stays">Stays &amp; Riads</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme hover:text-vert transition" href="../../gastronomy/" data-i18n="nav.cat_gastronomy">Gastronomy</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme hover:text-vert transition" href="../../experiences/index.html" data-i18n="nav.cat_experiences">Experiences</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme hover:text-vert transition" href="../../destinations.html" data-i18n="nav.cat_museums">Monuments &amp; Museums</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme hover:text-vert transition" href="../../transport/index.html" data-i18n="nav.cat_transport">Transport &amp; Rental</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme hover:text-vert transition" href="../../programmes/index.html" data-i18n="nav.cat_itineraries">Itineraries</a>\n            <a class="block px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme hover:text-vert transition" href="../../guides/index.html" data-i18n="nav.cat_guides">Travel Guides</a>\n          </div>\n        </div>\n        <a class="hover:text-vert transition" href="../../guides/histoire.html" data-i18n="nav.history">Market</a>\n        <a class="text-vert font-bold transition" href="./" data-i18n="nav.blog">Blog</a>\n        <a class="hover:text-vert transition" href="../../contact.html" data-i18n="nav.contact">Contact</a>\n      </nav>\n\n      <div class="flex items-center gap-2 sm:gap-4">\n        <div class="relative inline-block text-left" id="lang-menu-container">\n          <button id="lang-menu-button" class="flex items-center gap-2 bg-white border border-sable/20 text-sm font-semibold rounded-xl px-3 py-2 outline-none text-sombre cursor-pointer hover:border-sable transition" type="button">\n            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30" width="20" height="15" class="rounded-sm shadow-sm"><clipPath id="s"><path d="M0,0 v30 h60 v-30 z"/></clipPath><clipPath id="t"><path d="M30,15 h30 v15 z v-15 h-30 z h-30 v-15 z v15 h30 z"/></clipPath><g clip-path="url(#s)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#t)" stroke="#C8102E" stroke-width="4"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>\n            <span id="current-lang-label">EN</span>\n            <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>\n          </button>\n\n          <div id="lang-menu-dropdown" class="hidden absolute right-0 mt-2 w-32 bg-white border border-sable/20 rounded-xl shadow-lg z-50 overflow-hidden">\n            <button onclick="switchLanguage(\'en\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30" width="20" height="15" class="rounded-sm shadow-sm"><clipPath id="s2"><path d="M0,0 v30 h60 v-30 z"/></clipPath><clipPath id="t2"><path d="M30,15 h30 v15 z v-15 h-30 z h-30 v-15 z v15 h30 z"/></clipPath><g clip-path="url(#s2)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#t2)" stroke="#C8102E" stroke-width="4"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>\n              English\n            </button>\n            <button onclick="switchLanguage(\'fr\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3 2" width="20" height="15" class="rounded-sm shadow-sm"><rect width="3" height="2" fill="#ED2939"/><rect width="2" height="2" fill="#fff"/><rect width="1" height="2" fill="#002395"/></svg>\n              Français\n            </button>\n            <button onclick="switchLanguage(\'es\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 500" width="20" height="15" class="rounded-sm shadow-sm"><rect width="750" height="500" fill="#c60b1e"/><rect y="125" width="750" height="250" fill="#ffc400"/></svg>\n              Español\n            </button>\n            <button onclick="switchLanguage(\'ar\')" class="w-full flex items-center gap-3 px-4 py-2.5 text-sm font-medium text-sombre hover:bg-creme transition text-left" type="button">\n              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600" width="20" height="15" class="rounded-sm shadow-sm"><rect width="900" height="600" fill="#c1272d"/><polygon fill="none" stroke="#006233" stroke-width="15" points="450,170 361,441 593,273 307,273 639,441"/></svg>\n              العربية\n            </button>\n          </div>\n        </div>\n\n        <button onclick="document.getElementById(\'mobile-menu\').classList.toggle(\'hidden\')" id="mobile-menu-btn" class="md:hidden bg-white p-2 rounded-xl border border-sable/20 text-sombre hover:text-vert transition focus:outline-none" type="button">\n          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"></path></svg>\n        </button>\n      </div>\n    </div>\n\n    <!-- Menu mobile -->\n    <div class="hidden md:hidden absolute top-20 left-0 w-full bg-creme/95 backdrop-blur-md border-b border-sable/15 shadow-xl px-6 py-6 transition-all max-h-[80vh] overflow-y-auto z-50" id="mobile-menu">\n      <div class="flex items-center justify-between pb-4 mb-4 border-b border-sable/20">\n        <span class="text-xs font-bold text-sable uppercase tracking-wider" data-i18n="mobile_menu.language_title">Language / Langue</span>\n        <div class="flex gap-2">\n          <button onclick="switchLanguage(\'en\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">EN</button>\n          <button onclick="switchLanguage(\'fr\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">FR</button>\n          <button onclick="switchLanguage(\'es\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">ES</button>\n          <button onclick="switchLanguage(\'ar\')" class="px-2.5 py-1 bg-white border border-sable/20 rounded-lg text-xs font-semibold hover:border-vert transition" type="button">AR</button>\n        </div>\n      </div>\n\n      <nav class="flex flex-col gap-3 text-base font-medium text-sombre/90">\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../index.html">\n          <span data-i18n="nav.home">Home</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../destinations.html">\n          <span data-i18n="nav.cities">Cities &amp; Destinations</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <div>\n          <button onclick="toggleMobileCategories()" class="w-full flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold text-left" type="button">\n            <span data-i18n="nav.categories">Categories</span>\n            <svg id="categories-arrow" class="w-4 h-4 transform transition-transform duration-200 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>\n          </button>\n          <div id="mobile-categories-dropdown" class="hidden flex flex-col gap-2 pl-11 py-2 mt-1 border-l-2 border-sable/30 text-sm">\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../riads/index.html" data-i18n="nav.cat_stays">Stays &amp; Riads</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../gastronomy/" data-i18n="nav.cat_gastronomy">Gastronomy</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../experiences/index.html" data-i18n="nav.cat_experiences">Experiences</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../destinations.html" data-i18n="nav.cat_museums">Monuments &amp; Museums</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../transport/index.html" data-i18n="nav.cat_transport">Transport &amp; Rental</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../programmes/index.html" data-i18n="nav.cat_itineraries">Itineraries</a>\n            <a class="py-1.5 hover:text-vert transition text-sombre/80" href="../../guides/index.html" data-i18n="nav.cat_guides">Travel Guides</a>\n          </div>\n        </div>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../guides/histoire.html">\n          <span data-i18n="nav.history">Market of Morocco</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="./">\n          <span data-i18n="nav.blog">Blog</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n        <a class="flex items-center justify-between py-2.5 px-3 rounded-xl hover:bg-white/60 hover:text-vert transition font-semibold" href="../../contact.html">\n          <span data-i18n="nav.contact">Contact</span>\n          <span class="text-xs text-gray-400">→</span>\n        </a>\n      </nav>\n<a href="best-time-to-visit-chefchaouen.html" data-city="Chefchaouen" data-category="Guides" data-slug="best-time-to-visit-chefchaouen" class="blog-card group bg-white rounded-3xl overflow-hidden border border-sable/20 shadow-sm hover:shadow-md transition flex flex-col">\n          <div class="h-48 overflow-hidden relative">\n            <img src="../../images/chefchaouen/best-time-to-visit-chefchaouen-hero.webp" alt="Best Time to Visit Chefchaouen: A Complete Season-by-Season Guide" class="w-full h-full object-cover group-hover:scale-105 transition duration-300" />\n            <span data-ch-card-cat class="absolute top-3 left-3 bg-vert text-white text-xs font-bold px-3 py-1 rounded-full">City Guides</span>\n          </div>\n          <div class="p-5 flex-grow flex flex-col justify-between space-y-3">\n            <div class="space-y-2">\n              <div class="flex items-center justify-between text-xs font-semibold text-sable">\n                <span data-ch-card-city>Chefchaouen</span>\n              </div>\n              <h3 data-ch-card-title class="text-lg font-bold text-vert group-hover:text-sombre transition leading-snug">Best Time to Visit Chefchaouen: A Complete Season-by-Season Guide</h3>\n              <p data-ch-card-desc class="text-sm text-sombre/80 line-clamp-3 leading-relaxed">Discover the best time to visit Chefchaouen for mild weather, fewer crowds, photography, and hiking in the Rif Mountains.</p>\n            </div>\n            <div class="pt-2 text-xs font-bold text-vert group-hover:translate-x-1 transition inline-flex items-center">\n              <span data-ch-card-cta>Read Guide →</span>\n            </div>\n          </div>\n        </a>\n      </div>\n  </header>'
HUB_FOOTER = '<footer class="bg-vert text-creme pt-12 pb-8 px-4 sm:px-6 lg:px-8 mt-16 rounded-t-3xl">\n    <div class="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-8 mb-12">\n      <div>\n        <h3 class="text-xl font-bold mb-3 text-white">Morocco<span class="text-sable">TripMap</span></h3>\n        <p class="text-xs text-creme/80 leading-relaxed" data-i18n-html="footer.about_text">\n          Discover. Plan. Experience Morocco.<br/>\n          The premier tourism directory and cultural travel guide for visitors exploring Morocco.\n        </p>\n      </div>\n      <div>\n        <h4 class="text-sm font-semibold text-sable mb-3 uppercase tracking-wider" data-i18n="footer.recommended_title">Recommended Pages</h4>\n        <ul class="text-xs space-y-2 text-creme/80">\n          <li><a class="hover:text-white transition" href="../../marrakech.html" data-i18n="footer.link_marrakech">Marrakech Travel Guide</a></li>\n          <li><a class="hover:text-white transition" href="../../fes.html" data-i18n="footer.link_fes">Fes Travel Guide</a></li>\n          <li><a class="hover:text-white transition" href="../../azilal.html" data-i18n="azilal_page.footer_link">Azilal Travel Guide</a></li>\n          <li><a class="hover:text-white transition" href="../../sidi-ifni.html" data-i18n="footer.link_sidi_ifni">Sidi Ifni Wild Coast</a></li>\n          <li><a class="hover:text-white transition" href="../../tiznit.html" data-i18n="footer.link_tiznit">Tiznit Silver City</a></li>\n          <li><a class="hover:text-white transition" href="../../agadir.html" data-i18n="footer.link_agadir">Agadir Sun & Beach</a></li>\n          <li><a class="hover:text-white transition" href="../../chefchaouen.html" data-i18n="footer.link_chefchaouen">Chefchaouen Blue Pearl</a></li>\n          <li><a class="hover:text-white transition" href="../../casablanca.html" data-i18n="footer.link_casablanca">Casablanca Guide</a></li>\n          <li><a class="hover:text-white transition" href="./" data-i18n="footer.link_blog">Travel Blog & Tips</a></li>\n          <li><a class="hover:text-white transition font-semibold text-sable" href="../../destinations.html" data-i18n="footer.link_all_destinations">All Destinations →</a></li>\n        </ul>\n      </div>\n      <div>\n        <h4 class="text-sm font-semibold text-sable mb-3 uppercase tracking-wider" data-i18n="footer.categories_title">Travel Categories</h4>\n        <ul class="text-xs space-y-2 text-creme/80">\n          <li><a class="hover:text-white transition" href="../../riads/index.html" data-i18n="footer.link_stays">Authentic Riads &amp; Hotels</a></li>\n          <li><a class="hover:text-white transition" href="../../gastronomy/" data-i18n="footer.link_restaurants">Moroccan Gastronomy &amp; Food</a></li>\n          <li><a class="hover:text-white transition" href="../../experiences/index.html" data-i18n="footer.link_experiences">Desert Tours &amp; Activities</a></li>\n          <li><a class="hover:text-white transition" href="../../transport/index.html" data-i18n="footer.link_transport">Transport &amp; Rental Cars</a></li>\n          <li><a class="hover:text-white transition" href="../../programmes/index.html" data-i18n="footer.link_itineraries">Circuits &amp; Itineraries</a></li>\n          <li><a class="hover:text-white transition" href="./" data-i18n="footer.link_blog">Travel Blog &amp; Tips</a></li>\n        </ul>\n      </div>\n      <div>\n        <h4 class="text-sm font-semibold text-sable mb-3 uppercase tracking-wider" data-i18n="footer.connect_title">Connect</h4>\n        <p class="text-xs text-creme/80 mb-3" data-i18n="footer.youtube_text">Follow our YouTube channel for video travel guides:</p>\n        <a class="inline-flex items-center gap-2 bg-red-600 text-white text-xs font-semibold px-3 py-2 rounded-xl hover:bg-red-700 transition" href="https://youtube.com/@moroccotripmap" rel="noopener noreferrer" target="_blank">\n          <svg class="w-4 h-4 rtl:rotate-180" fill="currentColor" viewBox="0 0 24 24"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"></path></svg>\n          @moroccotripmap\n        </a>\n      </div>\n    </div>\n    <div class="max-w-7xl mx-auto border-t border-creme/10 pt-6 flex flex-col sm:flex-row justify-between items-center gap-3 text-xs text-creme/70">\n      <p data-i18n="footer.copyright">© MoroccoTripMap. All rights reserved.</p>\n      <p>Created by <a class="text-sable underline font-semibold hover:text-white transition" href="https://kamliseo.com" rel="noopener noreferrer" target="_blank">Kamliseo</a></p>\n    </div>\n  </footer>'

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
            cat_lbl = it.get("category_label") or it.get("category") or ""
            if isinstance(cat_lbl, dict):
                cat_lbl = cat_lbl.get(l) or cat_lbl.get("en") or ""
            badge_txt = " · ".join(x for x in (city, str(cat_lbl)) if x)
            badge = f'<span class="text-xs uppercase tracking-wide text-vert font-medium">{html.escape(badge_txt)}</span>' if badge_txt else ""
            hero = it.get("hero_image") or ""
            if not hero and isinstance(it.get("hero_images"), list) and it["hero_images"]:
                h0 = it["hero_images"][0]
                hero = (h0.get("url") or h0.get("src") or "") if isinstance(h0, dict) else str(h0)
            if not hero:
                hero = it.get("city_hero") or ""
            if hero and not hero.startswith(("http://", "https://", "/")):
                hero = "../../" + hero.lstrip("./")
            img_html = (
                f'<a href="{href}" class="block aspect-[16/10] w-full overflow-hidden bg-sable/20">'
                f'<img src="{html.escape(hero)}" alt="{html.escape(title)}" loading="lazy" '
                f'class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" '
                f'onerror="this.closest(\'a\').style.display=\'none\'" /></a>'
            ) if hero else ""
            rt_val = it.get("reading_time")
            if isinstance(rt_val, dict):
                rt_val = rt_val.get(l) or rt_val.get("en") or ""
            meta = " · ".join(str(x) for x in (it.get("date"), rt_val) if x)
            meta_html = f'<p class="text-xs opacity-65 mt-auto pt-2">{html.escape(meta)}</p>' if meta else ""
            cards.append(
                f'<article class="group rounded-2xl border border-sable/25 bg-creme overflow-hidden flex flex-col shadow-sm hover:shadow-md transition-shadow">'
                f'{img_html}'
                f'<div class="p-5 sm:p-6 flex flex-col gap-2.5 flex-1">'
                f'{badge}'
                f'<h2 class="text-lg font-semibold leading-snug"><a href="{href}" class="hover:text-vert transition-colors">{html.escape(title)}</a></h2>'
                f'<p class="text-sm opacity-85 line-clamp-3">{html.escape(excerpt)}</p>'
                f'{meta_html}'
                f'</div></article>'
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
  <script src="https://cdn.tailwindcss.com"></script>
  {HUB_TW_CONFIG}
</head>
<body class="min-h-screen flex flex-col bg-creme text-sombre">
  {HUB_HEADER}
  <main class="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <div class="mb-8 flex flex-wrap items-end justify-between gap-4">
      <div>
        <nav aria-label="Breadcrumb" class="text-xs text-sombre/70 mb-2"><a href="../../{l}/" class="hover:text-vert">Home</a> <span class="mx-1">/</span> <span>Blog</span></nav>
        <p class="text-xs uppercase tracking-widest text-vert font-semibold">MoroccoTripMap</p>
        <h1 class="text-3xl sm:text-4xl font-bold mt-1">Blog ({l.upper()})</h1>
      </div>
      <p class="text-sm opacity-75">{len(cards)} articles</p>
    </div>
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 lg:gap-8">
    {"".join(cards)}
  {HUB_FOOTER}
  <script src="../../js/i18n.js"></script>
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
