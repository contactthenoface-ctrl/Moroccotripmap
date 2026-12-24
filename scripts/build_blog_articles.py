import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_DATA_PATH = ROOT / "blog" / "articles.json"
REF_HTML = ROOT / "index.html"
BASE = "/Moroccotripmap"

LANG_META = {
    "fr": {"dir": "ltr", "label": "FR", "back": "Retour au blog", "related": "À lire aussi", "highlights": "Points clés"},
    "en": {"dir": "ltr", "label": "EN", "back": "Back to blog", "related": "Read next", "highlights": "Key takeaways"},
    "es": {"dir": "ltr", "label": "ES", "back": "Volver al blog", "related": "Leer también", "highlights": "Puntos clave"},
    "ar": {"dir": "rtl", "label": "AR", "back": "العودة إلى المدونة", "related": "اقرأ أيضا", "highlights": "أبرز النقاط"},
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
    m_cfg = re.search(r"<script[^>]*>\s*tailwind\.config\s*=.*?</script>", ref_text, flags=re.S | re.I)
    tw_cfg = m_cfg.group(0) if m_cfg else ""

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
    return tw_cfg, header_html, drawer_html, footer_html

def rewrite_rel_paths(block: str, prefix: str) -> str:
    if not block:
        return ""
    def repl(m):
        attr, val = m.group(1), m.group(2)
        if val.startswith(("http://", "https://", "/", "#", "mailto:", "tel:", "data:", "javascript:")):
            return m.group(0)
        return f'{attr}="{prefix}/{val.lstrip("./")}"'
    return re.sub(r'\b(href|src)=["\']([^"\']+)["\']', repl, block)

def render_sections(sections: list) -> str:
    out = []
    for sec in sections:
        heading = html.escape(sec.get("heading", ""))
        paragraphs = sec.get("paragraphs", [])
        bullets = sec.get("bullets", [])
        tip = sec.get("tip", "")

        p_html = "\n".join(f"<p>{html.escape(p)}</p>" for p in paragraphs)
        b_html = ""
        if bullets:
            items = "\n".join(f"<li>{html.escape(b)}</li>" for b in bullets)
            b_html = f'<ul class="list-disc ps-6 space-y-2 text-sombre/90">{items}</ul>'
        tip_html = ""
        if tip:
            tip_html = (
                f'<div class="rounded-xl border-s-4 border-vert bg-creme p-4 text-sm text-sombre/90">'
                f"{html.escape(tip)}</div>"
            )
        out.append(
            f'<section class="space-y-4">'
            f'<h2 class="text-2xl font-extrabold text-vert tracking-tight">{heading}</h2>'
            f'<div class="space-y-4 text-base leading-relaxed text-sombre/90">{p_html}</div>'
            f"{b_html}{tip_html}</section>"
        )
    return "\n".join(out)

def render_article(lang: str, article: dict, all_articles: list, shell: tuple) -> None:
    tw_cfg, ref_header, ref_drawer, ref_footer = shell
    meta = LANG_META[lang]
    slug = article["slug"]
    loc = article["i18n"].get(lang) or article["i18n"]["fr"]

    header_html = rewrite_rel_paths(ref_header, "../..")
    drawer_html = rewrite_rel_paths(ref_drawer, "../..")
    footer_html = rewrite_rel_paths(ref_footer, "../..")

    highlights_items = "\n".join(f"<li>{html.escape(h)}</li>" for h in loc.get("highlights", []))
    highlights_box = ""
    if highlights_items:
        highlights_box = (
            f'<aside class="rounded-2xl border border-sable/25 bg-white p-6 shadow-sm space-y-3">'
            f'<h2 class="text-sm font-extrabold uppercase tracking-wider text-vert">{html.escape(meta["highlights"])}</h2>'
            f'<ul class="list-disc ps-5 space-y-2 text-sm text-sombre/90">{highlights_items}</ul>'
            f"</aside>"
        )

    related = [a for a in all_articles if a["slug"] != slug][:2]
    related_cards = []
    for r in related:
        rloc = r["i18n"].get(lang) or r["i18n"]["fr"]
        related_cards.append(
            f'<a href="{html.escape(r["slug"])}.html" class="group rounded-2xl border border-sable/20 bg-white overflow-hidden shadow-sm flex flex-col">'
            f'<div class="aspect-[16/10] bg-creme overflow-hidden">'
            f'<img src="{html.escape(r.get("hero", ""))}" alt="{html.escape(rloc["title"])}" loading="lazy" class="w-full h-full object-cover group-hover:scale-105 transition duration-300" onerror="this.closest(\'div\').style.display=\'none\'" />'
            f"</div>"
            f'<div class="p-4 space-y-1.5">'
            f'<p class="text-xs font-bold uppercase text-sable">{html.escape(r.get("city_key", ""))}</p>'
            f'<h3 class="font-bold text-sombre group-hover:text-vert transition">{html.escape(rloc["title"])}</h3>'
            f"</div></a>"
        )
    related_section = ""
    if related_cards:
        related_section = (
            f'<section class="pt-8 border-t border-sable/20 space-y-4">'
            f'<h2 class="text-xl font-extrabold text-sombre">{html.escape(meta["related"])}</h2>'
            f'<div class="grid grid-cols-1 sm:grid-cols-2 gap-5">{"".join(related_cards)}</div>'
            f"</section>"
        )

    lang_payload = json.dumps({"base": BASE, "slug": slug, "label": meta["label"]}, ensure_ascii=False)

    doc = f"""<!doctype html>
<html lang="{lang}" dir="{meta['dir']}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(loc['title'])} | MoroccoTripMap</title>
  <meta name="description" content="{html.escape(loc.get('excerpt', ''))}" />
  <script src="https://cdn.tailwindcss.com"></script>
  {tw_cfg}
</head>
<body class="min-h-screen flex flex-col bg-creme text-sombre">
  {header_html}
  {drawer_html}

  <header class="relative w-full bg-vert text-creme overflow-hidden">
    <img src="{html.escape(article.get('hero', ''))}" alt="{html.escape(loc['title'])}" class="absolute inset-0 w-full h-full object-cover opacity-30" onerror="this.style.display='none'" />
    <div class="relative max-w-4xl mx-auto px-4 sm:px-6 py-12 sm:py-16 space-y-4">
      <a href="./" class="inline-flex items-center text-xs font-bold uppercase tracking-wider text-sable hover:underline">← {html.escape(meta['back'])}</a>
      <h1 class="text-2xl sm:text-4xl font-extrabold tracking-tight leading-tight">{html.escape(loc['title'])}</h1>
      <div class="flex flex-wrap items-center gap-3 text-xs sm:text-sm text-creme/85">
        <span>{html.escape(article.get('date', ''))}</span>
        <span>·</span>
        <span>{html.escape(loc.get('read_time', ''))}</span>
      </div>
    </div>
  </header>

  <main class="flex-grow max-w-4xl w-full mx-auto px-4 sm:px-6 py-10 space-y-8">
    <p class="text-lg leading-relaxed text-sombre/90 font-medium">{html.escape(loc.get('excerpt', ''))}</p>
    {highlights_box}
    <article class="rounded-2xl border border-sable/20 bg-white p-6 sm:p-10 shadow-sm space-y-8">
      {render_sections(loc.get("sections", []))}
    </article>
    {related_section}
  </main>

  {footer_html}

  <script id="mtm-article-meta" type="application/json">{lang_payload}</script>
  <script>
  (function () {{
    const meta = JSON.parse(document.getElementById("mtm-article-meta").textContent);
    const curLang = document.getElementById("current-lang");
    if (curLang) curLang.textContent = meta.label;

    const langBtn = document.getElementById("lang-menu-button");
    const langDd = document.getElementById("lang-menu-dropdown");
    if (langBtn && langDd) {{
      langBtn.addEventListener("click", (e) => {{
        e.preventDefault(); e.stopPropagation();
        const open = langDd.classList.toggle("hidden");
        langBtn.setAttribute("aria-expanded", String(!open));
      }});
      document.addEventListener("click", (e) => {{
        if (!langDd.contains(e.target) && !langBtn.contains(e.target)) {{
          langDd.classList.add("hidden");
          langBtn.setAttribute("aria-expanded", "false");
        }}
      }});
      langDd.querySelectorAll("a").forEach((a) => {{
        const raw = (a.getAttribute("data-lang") || a.getAttribute("href") || a.textContent || "").toLowerCase();
        const code = ["fr","en","es","ar"].find((c) => new RegExp(`(^|[^a-z])${{c}}([^a-z]|$)`).test(raw));
        if (code) a.setAttribute("href", `${{meta.base}}/${{code}}/blog/${{meta.slug}}.html`);
      }});
    }}

    const mobBtn = document.getElementById("mobile-menu-button");
    const mobMenu = document.getElementById("mobile-menu");
    if (mobBtn && mobMenu) {{
      mobBtn.addEventListener("click", (e) => {{
        e.preventDefault(); e.stopPropagation();
        const isHidden = mobMenu.classList.toggle("hidden");
        mobBtn.setAttribute("aria-expanded", String(!isHidden));
      }});
    }}
  }})();
  </script>
</body>
</html>
"""
    out_dir = ROOT / lang / "blog"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{slug}.html").write_text(doc, encoding="utf-8")

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/build_blog_articles.py blog/articles/agadir-food-guide.json")
        sys.exit(1)
    article_path = ROOT / sys.argv[1] if not Path(sys.argv[1]).is_absolute() else Path(sys.argv[1])
    article = json.loads(article_path.read_text(encoding="utf-8"))
    all_articles = json.loads(INDEX_DATA_PATH.read_text(encoding="utf-8")) if INDEX_DATA_PATH.exists() else [article]
    shell = extract_shell(REF_HTML.read_text(encoding="utf-8"))
    for lang in ("fr", "en", "es", "ar"):
        render_article(lang, article, all_articles, shell)
    print(f"OK: {article['slug']} généré en FR, EN, ES, AR")

if __name__ == "__main__":
    main()
