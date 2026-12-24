import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "blog" / "articles.json"
BASE = "/Moroccotripmap"

UI = {
    "fr": {
        "dir": "ltr",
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
        "prefix": "../..",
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
        "prefix": "../..",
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
        "prefix": "../..",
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
        "prefix": "../..",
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

def render_index(lang: str, articles: list, out_path: Path, prefix: str) -> None:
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

    city_options = ['<option value="">' + html.escape(cfg["all_cities"]) + "</option>"]
    for k, label in cfg["cities"].items():
        city_options.append(f'<option value="{html.escape(k)}">{html.escape(label)}</option>')

    tag_buttons = [
        f'<button type="button" data-tag="" class="mtm-tag active rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-[#185336] text-white border-[#185336]">{html.escape(cfg["all_tags"])}</button>'
    ]
    for k, label in cfg["tags"].items():
        tag_buttons.append(
            f'<button type="button" data-tag="{html.escape(k)}" class="mtm-tag rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-white text-[#1f2937] border-[#d6cfc2] hover:border-[#185336]">{html.escape(label)}</button>'
        )

    lang_links = []
    for code, name in [("fr", "FR"), ("en", "EN"), ("es", "ES"), ("ar", "AR")]:
        href = f"{BASE}/{code}/blog/"
        active = "bg-[#185336] text-white" if code == lang else "bg-[#f3efe6] text-[#1f2937] hover:bg-[#e7e0d2]"
        lang_links.append(f'<a href="{href}" class="px-2.5 py-1 rounded-md text-xs font-bold {active}">{name}</a>')

    payload = json.dumps({
        "lang": lang,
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
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="min-h-screen flex flex-col bg-[#faf7f2] text-[#1f2937]">
  <header class="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-[#e5dfd3]">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
      <a href="{prefix}/index.html" class="font-extrabold tracking-tight text-[#185336] text-lg">MoroccoTripMap</a>
      <nav class="flex items-center gap-1">{"".join(lang_links)}</nav>
    </div>
  </header>

  <section class="bg-[#185336] text-white">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <p class="text-xs font-bold uppercase tracking-widest text-[#d4a86a] mb-2">{html.escape(cfg['hero_badge'])}</p>
      <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight mb-3">{html.escape(cfg['h1'])}</h1>
      <p class="text-white/90 max-w-2xl text-sm sm:text-base">{html.escape(cfg['subtitle'])}</p>
    </div>
  </section>

  <main class="flex-grow max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
    <section class="bg-white rounded-2xl border border-[#e5dfd3] p-4 sm:p-6 shadow-sm space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div class="md:col-span-2">
          <label for="mtm-search" class="block text-xs font-bold uppercase tracking-wider text-[#57534e] mb-1.5">{html.escape(cfg['search_label'])}</label>
          <input id="mtm-search" type="search" placeholder="{html.escape(cfg['search_placeholder'])}" class="w-full rounded-xl border border-[#d6cfc2] bg-[#faf7f2] px-4 py-2.5 text-sm focus:outline-none focus:border-[#185336]" />
        </div>
        <div>
          <label for="mtm-city" class="block text-xs font-bold uppercase tracking-wider text-[#57534e] mb-1.5">{html.escape(cfg['city_label'])}</label>
          <select id="mtm-city" class="w-full rounded-xl border border-[#d6cfc2] bg-[#faf7f2] px-3.5 py-2.5 text-sm focus:outline-none focus:border-[#185336]">
            {"".join(city_options)}
          </select>
        </div>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-3 pt-1">
        <div class="flex flex-wrap items-center gap-2" id="mtm-tags">
          <span class="text-xs font-bold uppercase tracking-wider text-[#57534e] me-1">{html.escape(cfg['tags_label'])}:</span>
          {"".join(tag_buttons)}
        </div>
        <span id="mtm-count" class="text-xs font-semibold text-[#57534e]"></span>
      </div>
    </section>

    <section id="mtm-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"></section>
  </main>

  <footer class="border-t border-[#e5dfd3] bg-white py-6 text-center text-xs text-[#57534e]">
    MoroccoTripMap · <a href="{prefix}/index.html" class="underline hover:text-[#185336]">Site</a>
  </footer>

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
        gridEl.innerHTML = `<div class="col-span-full rounded-2xl border border-[#e5dfd3] bg-white p-10 text-center text-sm text-[#57534e]">${{esc(data.empty)}}</div>`;
        return;
      }}

      gridEl.innerHTML = list.map((a) => {{
        const cityLabel = data.cities[a.city_key] || a.city_key;
        const badges = (a.tags_key || []).map((t) => `<span class="rounded-full bg-[#f3efe6] px-2.5 py-0.5 text-[11px] font-semibold text-[#185336]">${{esc(data.tags[t] || t)}}</span>`).join("");
        const meta = [a.date, a.read_time].filter(Boolean).join(" · ");
        return `
          <article class="group rounded-2xl overflow-hidden border border-[#e5dfd3] bg-white shadow-sm flex flex-col">
            <a href="${{esc(a.href)}}" class="block aspect-[16/10] bg-[#ece6da] overflow-hidden">
              <img src="${{esc(a.hero)}}" alt="${{esc(a.title)}}" loading="lazy" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" onerror="this.closest('a').style.display='none'" />
            </a>
            <div class="p-5 flex-grow flex flex-col space-y-3">
              <div class="flex flex-wrap items-center justify-between gap-2 text-xs font-bold text-[#9a6b2f]">
                <span>${{esc(cityLabel)}}</span>
                <span class="text-[#78716c] font-normal">${{esc(meta)}}</span>
              </div>
              <h2 class="text-lg font-bold leading-snug text-[#1f2937]">
                <a href="${{esc(a.href)}}" class="hover:text-[#185336] transition">${{esc(a.title)}}</a>
              </h2>
              <p class="text-sm text-[#57534e] line-clamp-3 flex-grow">${{esc(a.excerpt)}}</p>
              <div class="flex flex-wrap gap-1.5 pt-1">${{badges}}</div>
              <div class="pt-2">
                <a href="${{esc(a.href)}}" class="inline-flex items-center text-sm font-bold text-[#185336] hover:underline">${{esc(data.read_more)}} →</a>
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
          ? "mtm-tag active rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-[#185336] text-white border-[#185336]"
          : "mtm-tag rounded-full px-3.5 py-1.5 text-xs font-semibold border bg-white text-[#1f2937] border-[#d6cfc2] hover:border-[#185336]";
      }});
      render();
    }});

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
    for lang in ("fr", "en", "es", "ar"):
        render_index(lang, articles, ROOT / lang / "blog" / "index.html", "../..")
    render_index("fr", articles, ROOT / "blog" / "index.html", "..")
    print(f"OK: {len(articles)} articles -> 5 index générés")

if __name__ == "__main__":
    main()
