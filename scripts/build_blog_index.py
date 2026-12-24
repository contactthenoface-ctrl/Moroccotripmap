import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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
    target = f"{prefix}/{lang}/blog/" if lang else f"{prefix}/blog/"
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
        loc = a["i18n"].get(lang) or a["i18n"]["fr"]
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

    <section id="mtm-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"></section>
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
    const langBtn = document.getElementById("lang-menu-button");
    const langDd = document.getElementById("lang-menu-dropdown");
    const curLang = document.getElementById("current-lang-label") || document.getElementById("current-lang");
    if (curLang) curLang.textContent = data.label;

    const NAV = {{
      fr: {{"nav.destinations":"Destinations","nav.cities":"Villes & Destinations","nav.categories":"Cat\u00e9gories","nav.blog":"Blog","nav.contact":"Contact","nav.cat_stays":"H\u00e9bergements & Riads","nav.cat_gastronomy":"Gastronomie","nav.cat_experiences":"Exp\u00e9riences","nav.cat_museums":"Monuments & Mus\u00e9es","nav.cat_transport":"Transport & Location","nav.cat_itineraries":"Itin\u00e9raires","nav.cat_guides":"Guides de voyage"}},
      en: {{"nav.destinations":"Destinations","nav.cities":"Cities & Destinations","nav.categories":"Categories","nav.blog":"Blog","nav.contact":"Contact","nav.cat_stays":"Stays & Riads","nav.cat_gastronomy":"Gastronomy","nav.cat_experiences":"Experiences","nav.cat_museums":"Monuments & Museums","nav.cat_transport":"Transport & Rental","nav.cat_itineraries":"Itineraries","nav.cat_guides":"Travel Guides"}},
      es: {{"nav.destinations":"Destinos","nav.cities":"Ciudades y Destinos","nav.categories":"Categor\u00edas","nav.blog":"Blog","nav.contact":"Contacto","nav.cat_stays":"Alojamientos y Riads","nav.cat_gastronomy":"Gastronom\u00eda","nav.cat_experiences":"Experiencias","nav.cat_museums":"Monumentos y Museos","nav.cat_transport":"Transporte y Alquiler","nav.cat_itineraries":"Itinerarios","nav.cat_guides":"Gu\u00edas de viaje"}},
      ar: {{"nav.destinations":"\u0627\u0644\u0648\u062c\u0647\u0627\u062a","nav.cities":"\u0627\u0644\u0645\u062f\u0646 \u0648\u0627\u0644\u0648\u062c\u0647\u0627\u062a","nav.categories":"\u0627\u0644\u062a\u0635\u0646\u064a\u0641\u0627\u062a","nav.blog":"\u0627\u0644\u0645\u062f\u0648\u0646\u0629","nav.contact":"\u0627\u062a\u0635\u0644 \u0628\u0646\u0627","nav.cat_stays":"\u0627\u0644\u0625\u0642\u0627\u0645\u0629 \u0648\u0627\u0644\u0631\u064a\u0627\u0636","nav.cat_gastronomy":"\u0627\u0644\u0045\u0637\u0628\u062e","nav.cat_experiences":"\u0627\u0644\u062a\u062c\u0627\u0631\u0628","nav.cat_museums":"\u0627\u0644\u0645\u0639\u0627\u0644\u0645 \u0648\u0627\u0644\u0645\u062a\u0627\u062d\u0641","nav.cat_transport":"\u0627\u0644\u0646\u0642\u0644 \u0648\u0627\u0644\u0643\u0631\u0627\u0621","nav.cat_itineraries":"\u0627\u0644\u0628\u0631\u0627\u0645\u062c","nav.cat_guides":"\u0623\u062f\u0644\u0629 \u0627\u0644\u0633\u0641\u0631"}}
    }};
    const dict = NAV[data.lang] || NAV.fr;
    const FOOTER = {{
      fr: {{"footer.rights":"Tous droits r\u00e9serv\u00e9s","footer.legal":"Mentions l\u00e9gales","footer.privacy":"Confidentialit\u00e9","footer.contact":"Contact","footer.blog":"Blog"}},
      en: {{"footer.rights":"All rights reserved","footer.legal":"Legal Notice","footer.privacy":"Privacy Policy","footer.contact":"Contact","footer.blog":"Blog"}},
      es: {{"footer.rights":"Todos los derechos reservados","footer.legal":"Aviso legal","footer.privacy":"Privacidad","footer.contact":"Contacto","footer.blog":"Blog"}},
      ar: {{"footer.rights":"\u062c\u0645\u064a\u0639 \u0627\u0644\u062d\u0642\u0648\u0642 \u0645\u062d\u0641\u0648\u0638\u0629","footer.legal":"\u0627\u0644\u0625\u0634\u0639\u0627\u0631 \u0627\u0644\u0642\u0627\u0646\u0648\u0646\u064a","footer.privacy":"\u0633\u064a\u0627\u0633\u0629 \u0627\u0644\u062e\u0635\u0648\u0635\u064a\u0629","footer.contact":"\u0627\u062a\u0635\u0644 \u0628\u0646\u0627","footer.blog":"\u0627\u0644\u0645\u062f\u0648\u0646\u0629"}}
    }};
    const fdict = FOOTER[data.lang] || FOOTER.fr;
    document.querySelectorAll("footer [data-i18n]").forEach((el) => {{
      const k = el.getAttribute("data-i18n");
      if (fdict[k]) el.textContent = fdict[k];
    }});
    document.querySelectorAll('a[href$="/blog/"], a[href$="/blog"], a[href="blog/"], a[href="blog"]').forEach((a) => {{
      a.setAttribute("href", `${{data.base}}/${{data.lang}}/blog/`);
    }});
    if (!window.__mtmMenuBound) {{
      window.__mtmMenuBound = true;
      const langBtn = document.getElementById("lang-menu-button");
      const langDrop = document.getElementById("lang-menu-dropdown");
      const mobBtn = document.getElementById("mobile-menu-button");
      const mobMenu = document.getElementById("mobile-menu");
      if (langBtn && langDrop) {{
        langBtn.addEventListener("click", (e) => {{
          e.stopPropagation();
          langDrop.classList.toggle("hidden");
        }});
      }}
      if (mobBtn && mobMenu) {{
        mobBtn.addEventListener("click", (e) => {{
          e.stopPropagation();
          mobMenu.classList.toggle("hidden");
        }});
      }}
      document.addEventListener("click", () => {{
        if (langDrop) langDrop.classList.add("hidden");
      }});
      document.querySelectorAll("[data-lang]").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          const targetLang = btn.getAttribute("data-lang");
          if (targetLang) {{
            window.location.href = `${{data.base}}/${{targetLang}}/blog/`;
          }}
        }});
      }});
    }}
    document.querySelectorAll("[data-i18n]").forEach((el) => {{
      const k = el.getAttribute("data-i18n");
      if (dict[k]) el.textContent = dict[k];
    }});

    window.toggleMobileCategories = function () {{
      const dd = document.getElementById("mobile-categories-dropdown");
      const btn = document.getElementById("mobile-categories-btn");
      const arrow = document.getElementById("categories-arrow");
      if (!dd) return;
      const hidden = dd.classList.toggle("hidden");
      if (btn) btn.setAttribute("aria-expanded", String(!hidden));
      if (arrow) arrow.classList.toggle("rotate-180", !hidden);
    }};

    const catContainer = document.getElementById("categories-menu-container");
    const catDd = document.getElementById("categories-menu-dropdown");
    if (catContainer && catDd) {{
      document.addEventListener("click", (e) => {{
        if (!catContainer.contains(e.target)) catDd.classList.add("hidden");
      }});
    }}

    const langBtn = document.getElementById("lang-menu-button");
    const langDd = document.getElementById("lang-menu-dropdown");
    if (langBtn && langDd) {{
      langBtn.addEventListener("click", (e) => {{
        e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
        const isHidden = langDd.classList.toggle("hidden");
        langBtn.setAttribute("aria-expanded", String(!isHidden));
      }}, true);
      document.addEventListener("click", (e) => {{
        if (!langDd.contains(e.target) && !langBtn.contains(e.target)) {{
          langDd.classList.add("hidden");
          langBtn.setAttribute("aria-expanded", "false");
        }}
      }});
      langDd.querySelectorAll("a, button").forEach((el) => {{
        const raw = (el.getAttribute("data-lang") || el.getAttribute("href") || el.textContent || "").toLowerCase();
        const code = ["fr","en","es","ar"].find((c) => new RegExp(`(^|[^a-z])${{c}}([^a-z]|$)`).test(raw));
        if (!code) return;
        const target = `${{data.base}}/${{code}}/blog/`;
        if (el.tagName === "A") el.setAttribute("href", target);
        el.addEventListener("click", (e) => {{
          e.preventDefault();
          try {{ localStorage.setItem("mtm_lang", code); }} catch (_) {{}}
          window.location.href = target;
        }}, true);
      }});
    }}

    const mobBtn = document.getElementById("mobile-menu-button");
    const mobMenu = document.getElementById("mobile-menu");
    if (mobBtn && mobMenu) {{
      mobBtn.addEventListener("click", (e) => {{
        e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
        const isHidden = mobMenu.classList.toggle("hidden");
        mobBtn.setAttribute("aria-expanded", String(!isHidden));
      }}, true);
    }}

    function render() {{
      const q = (searchEl.value || "").trim().toLowerCase();
      const city = cityEl.value || "";

      const list = data.articles.filter((a) => {{
        if (city && a.city_key !== city) return false;
        if (activeTag && !(a.tags_key || []).includes(activeTag)) return false;
        if (q) {{
          const hay = [a.title, a.excerpt, data.cities[a.city_key] || "", a.slug].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});

      countEl.textContent = `${{list.length}} / ${{data.articles.length}} ${{data.showing}}`;

      if (!list.length) {{
        gridEl.innerHTML = `<div class="col-span-full rounded-2xl border border-sable/20 bg-white p-10 text-center text-sm text-sombre/70">${{esc(data.empty)}}</div>`;
        return;
      }}

      gridEl.innerHTML = list.map((a) => {{
        const cityLabel = data.cities[a.city_key] || a.city_key;
        const badges = (a.tags_key || []).map((t) => `<span class="rounded-full bg-creme px-2.5 py-0.5 text-[11px] font-semibold text-vert">${{esc(data.tags[t] || t)}}</span>`).join("");
        const meta = [a.date, a.read_time].filter(Boolean).join(" · ");
        return `
          <article class="group rounded-2xl overflow-hidden border border-sable/20 bg-white shadow-sm flex flex-col">
            <a href="${{esc(a.href)}}" class="block aspect-[16/10] bg-creme overflow-hidden">
              <img src="${{esc(a.hero)}}" alt="${{esc(a.title)}}" loading="lazy" class="w-full h-full object-cover group-hover:scale-105 transition duration-300" onerror="this.closest('a').style.display='none'" />
            </a>
            <div class="p-5 flex-grow flex flex-col space-y-3">
              <div class="flex flex-wrap items-center justify-between gap-2 text-xs font-bold text-sable">
                <span>${{esc(cityLabel)}}</span>
                <span class="text-sombre/60 font-normal">${{esc(meta)}}</span>
              </div>
              <h2 class="text-lg font-bold leading-snug text-sombre">
                <a href="${{esc(a.href)}}" class="hover:text-vert transition">${{esc(a.title)}}</a>
              </h2>
              <p class="text-sm text-sombre/80 line-clamp-3 flex-grow">${{esc(a.excerpt)}}</p>
              <div class="flex flex-wrap gap-1.5 pt-1">${{badges}}</div>
              <div class="pt-2">
                <a href="${{esc(a.href)}}" class="inline-flex items-center text-sm font-bold text-vert hover:underline">${{esc(data.read_more)}} →</a>
              </div>
            </div>
          </article>`;
      }}).join("");
    }}

    tagsWrap.addEventListener("click", (e) => {{
      const btn = e.target.closest(".mtm-tag");
      if (!btn) return;
      activeTag = btn.dataset.tag || "";
      tagsWrap.querySelectorAll(".mtm-tag").forEach((b) => {{
        const on = (b.dataset.tag || "") === activeTag;
        b.className = on
          ? "mtm-tag active rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-vert text-creme border-vert"
          : "mtm-tag rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-white text-sombre border-sable/30 hover:border-vert";
      }});
      render();
    }});

    
            if (!window.__mtmBlogNavBound) {{
        window.__mtmBlogNavBound = true;
        document.addEventListener("click", (e) => {{
          const langBtn = e.target.closest("#lang-menu-button, [data-lang-toggle]");
          const langDrop = document.getElementById("lang-menu-dropdown");
          const mobBtn = e.target.closest("#mobile-menu-button, [data-mobile-menu-toggle]");
          const mobMenu = document.getElementById("mobile-menu");

          const langChoice = e.target.closest("[data-lang]");
          if (langChoice) {{
            e.preventDefault();
            const code = langChoice.getAttribute("data-lang");
            const base = (data && data.base) ? data.base : "/Moroccotripmap";
            if (code) window.location.href = `${{base}}/${{code}}/blog/`;
            return;
          }}

          if (langBtn && langDrop) {{
            e.preventDefault();
            e.stopPropagation();
            langDrop.classList.toggle("hidden");
            if (mobMenu) mobMenu.classList.add("hidden");
            return;
          }}

          if (mobBtn && mobMenu) {{
            e.preventDefault();
            e.stopPropagation();
            mobMenu.classList.toggle("hidden");
            if (langDrop) langDrop.classList.add("hidden");
            return;
          }}

          if (langDrop && !e.target.closest("#lang-menu-dropdown")) {{
            langDrop.classList.add("hidden");
          }}
        }}, true);
      }}
      searchEl.addEventListener("input", render);
    cityEl.addEventListener("change", render);
    render();
  }})();
  </script>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")

def main():
    articles = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ref_text = REF_HTML.read_text(encoding="utf-8") if REF_HTML.exists() else ""
    shell = extract_shell(ref_text)
    for lang in ("fr", "en", "es", "ar"):
        render_index(lang, articles, ROOT / lang / "blog" / "index.html", "../..", shell)
    render_index("fr", articles, ROOT / "blog" / "index.html", "..", shell)
    print(f"OK: {len(articles)} articles -> 5 index générés")

if __name__ == "__main__":
    main()
