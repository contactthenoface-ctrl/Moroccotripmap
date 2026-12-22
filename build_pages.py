import json
import os
import re
from pathlib import Path

LANGS = ("en", "fr", "es", "ar")
BASE_URL = "https://moroccotripmap.com"
SRC_ROOT = Path(".")
OUT_ROOT = Path(".")
SHARED_JSONS = ("core.json", "common.json", "footer.json")
SKIP_FILES = {"404.html", "google_verification.html"}

EXCLUDED_DIRS = {"en", "fr", "es", "ar", "blog", ".git", "__pycache__"}

def discover_pages() -> list[Path]:
    pages = []
    for p in sorted(SRC_ROOT.rglob("*.html")):
        if p.name in SKIP_FILES:
            continue
        rel = p.relative_to(SRC_ROOT)
        if any(part in EXCLUDED_DIRS or part.startswith(".") for part in rel.parts[:-1]):
            continue
        pages.append(p)
    return pages

def deep_merge(base: dict, extra: dict) -> dict:
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            deep_merge(base[k], v)
        else:
            base[k] = v
    return base

def load_page_data(lang: str, page_stem: str) -> dict:
    merged = {}
    lang_dir = SRC_ROOT / "js/translations" / lang
    for fname in (*SHARED_JSONS, f"{page_stem}_page.json", f"{page_stem}.json"):
        fp = lang_dir / fname
        if fp.exists():
            try:
                d = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(d, dict):
                    deep_merge(merged, d)
            except Exception:
                pass
    return merged

def _lookup_exact(data: dict, key_path: str):
    if key_path in data and isinstance(data[key_path], str):
        return data[key_path]
    cur = data
    for part in key_path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur if isinstance(cur, str) else None

_OTHER_PAGE_CACHE = {}

def _lookup_other_page(lang: str, other_stem: str, sub_key: str):
    cache_key = (lang, other_stem)
    if cache_key not in _OTHER_PAGE_CACHE:
        fp = SRC_ROOT / "js/translations" / lang / f"{other_stem}_page.json"
        if not fp.exists():
            fp = SRC_ROOT / "js/translations" / lang / f"{other_stem}.json"
        if fp.exists():
            try:
                d = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
                _OTHER_PAGE_CACHE[cache_key] = d if isinstance(d, dict) else {}
            except Exception:
                _OTHER_PAGE_CACHE[cache_key] = {}
        else:
            _OTHER_PAGE_CACHE[cache_key] = {}
    other_data = _OTHER_PAGE_CACHE[cache_key]
    return _lookup_exact(other_data, f"{other_stem}_page.{sub_key}") or _lookup_exact(other_data, sub_key)


_CITY_PAGE_CACHE = {}

_CITY_PAGE_ALIASES = {
    "birds": "agadir_birds",
    "crocoparc": "agadir_crocoparc",
    "iles": "essaouira_iles",
    "paradise": "agadir_paradise",
    "plage": "essaouira_plage",
    "skala_port": "essaouira_skala_port",
    "skala_ville": "essaouira_skala_ville",
    "taghazout": "agadir_taghazout",
    # À ajuster selon la page prioritaire :
    "beach": "agadir_beach",
    "marina": "agadir_marina",
    "souk": "agadir_souk",
    "souks": "essaouira_souks",
}

def _lookup_city_page(lang: str, other_stem: str, sub_key: str):
    key = (lang, other_stem)
    if key not in _CITY_PAGE_CACHE:
        alias = _CITY_PAGE_ALIASES.get(other_stem)
        if alias:
            alias_file = SRC_ROOT / "js/translations" / lang / f"{alias}_page.json"
            hits = [alias_file] if alias_file.exists() else []
        else:
            hits = sorted((SRC_ROOT / "js/translations" / lang).glob(f"*_{other_stem}_page.json"))
        if len(hits) == 1:
            try:
                import json
                _CITY_PAGE_CACHE[key] = json.loads(hits[0].read_text(encoding="utf-8"))
            except Exception:
                _CITY_PAGE_CACHE[key] = {}
        else:
            _CITY_PAGE_CACHE[key] = {}
    data = _CITY_PAGE_CACHE[key]
    if isinstance(data, dict):
        return _lookup_exact(data, sub_key)
    return None

_GLOBAL_FALLBACKS = {
    "en": {
        "hero.badge": "Morocco Travel Guide",
        "hero.title_line1": "Explore Morocco",
        "hero.title_line2": "City by City",
        "hero.description": "Practical itineraries, places, and local guides across Morocco.",
        "hero.search_button": "Search",
        "partners.badge": "Trusted Partners",
        "partners.title": "Plan, Stay & Explore with Our Official Partners",
        "seo.title": "MoroccoTripMap",
        "seo.description": "Interactive travel guide and city maps for Morocco.",
        "seo.og_title": "MoroccoTripMap",
        "seo.og_description": "Interactive travel guide and city maps for Morocco.",
    },
    "fr": {
        "hero.badge": "Guide de voyage Maroc",
        "hero.title_line1": "Explorer le Maroc",
        "hero.title_line2": "Ville par ville",
        "hero.description": "Itinéraires pratiques, lieux et guides locaux à travers le Maroc.",
        "hero.search_button": "Rechercher",
        "partners.badge": "Partenaires de confiance",
        "partners.title": "Préparez, séjournez et explorez avec nos partenaires",
        "seo.title": "MoroccoTripMap",
        "seo.description": "Guide de voyage et cartes interactives du Maroc.",
        "seo.og_title": "MoroccoTripMap",
        "seo.og_description": "Guide de voyage et cartes interactives du Maroc.",
    },
    "es": {
        "hero.badge": "Guía de viaje Marruecos",
        "hero.title_line1": "Explora Marruecos",
        "hero.title_line2": "Ciudad a ciudad",
        "hero.description": "Itinerarios prácticos, lugares y guías locales por Marruecos.",
        "hero.search_button": "Buscar",
        "partners.badge": "Socios de confianza",
        "partners.title": "Planifica, alójate y explora con nuestros socios",
        "seo.title": "MoroccoTripMap",
        "seo.description": "Guía de viaje y mapas interactivos de Marruecos.",
        "seo.og_title": "MoroccoTripMap",
        "seo.og_description": "Guía de viaje y mapas interactivos de Marruecos.",
    },
    "ar": {
        "hero.badge": "دليل السفر إلى المغرب",
        "hero.title_line1": "اكتشف المغرب",
        "hero.title_line2": "مدينة بمدينة",
        "hero.description": "مسارات عملية وأماكن وأدلة محلية في أنحاء المغرب.",
        "hero.search_button": "بحث",
        "partners.badge": "شركاء موثوقون",
        "partners.title": "خطط وأقم واستكشف مع شركائنا الرسميين",
        "seo.title": "MoroccoTripMap",
        "seo.description": "دليل سفر وخرائط تفاعلية للمغرب.",
        "seo.og_title": "MoroccoTripMap",
        "seo.og_description": "دليل سفر وخرائط تفاعلية للمغرب.",
    },
}

def get_val(data: dict, key_path: str, page_stem: str, lang: str = "en"):
    val = _lookup_exact(data, key_path)
    if val is not None:
        return val
    if key_path.startswith("casablanca_corniche."):
        sub = key_path[len("casablanca_corniche."):]
        val = _lookup_exact(data, sub)
        if val is not None:
            return val
        val = _lookup_other_page(lang, "casablanca_corniche", sub)
        if val is not None:
            return val
    if "." in key_path:
        ns, rest = key_path.split(".", 1)
        if ns.endswith("_nearby"):
            val = _lookup_other_page(lang, ns, rest)
            if val is not None:
                return val
        if ns.endswith("_page"):
            stem = ns[:-5]
            val = _lookup_city_page(lang, stem, rest)
            if val is not None:
                return val
    for shared in ("common", "core"):
        val = _lookup_other_page(lang, shared, key_path)
        if val is not None:
            return val
    prefix = f"{page_stem}_page."
    if key_path.startswith(prefix):
        val = _lookup_exact(data, key_path[len(prefix):])
        if val is not None:
            return val
    if "_page." in key_path:
        other_stem, rest = key_path.split("_page.", 1)
        if other_stem and rest:
            val = _lookup_other_page(lang, other_stem, rest)
            if val is not None:
                return val
    if "." in key_path:
        tail = key_path.split(".")[-1]
        val = _lookup_exact(data, tail)
        if val is not None:
            return val
    if key_path.endswith(".seo.og_title"):
        alt = get_val(data, key_path[:-9] + ".title", page_stem, lang)
        if alt is not None:
            return alt
    if key_path.endswith(".seo.og_description"):
        alt = get_val(data, key_path[:-15] + ".description", page_stem, lang)
        if alt is not None:
            return alt

    if key_path.startswith("faq."):
        dest = SRC_ROOT / "js/translations" / lang / "destinations_page.json"
        if dest.exists():
            import json
            data_dest = json.loads(dest.read_text(encoding="utf-8"))
            val = _lookup_exact(data_dest, key_path)
            if val is not None:
                return val

    fb = _GLOBAL_FALLBACKS.get(lang, {}).get(key_path)
    if fb is not None:
        return fb


    if key_path.endswith(".overview.p3"):
        base = key_path[:-2]
        for alt_key in (base + "p2", base + "p1"):
            alt = get_val(data, alt_key, page_stem, lang)
            if alt is not None:
                return alt
    if key_path.endswith(".food.p2"):
        alt = get_val(data, key_path[:-2] + "p1", page_stem, lang)
        if alt is not None:
            return alt

    return None

def strip_attr(tag: str, attr_name: str) -> str:
    return re.sub(rf'\s+\b{re.escape(attr_name)}=(["\'])[^"\']*\1', "", tag, flags=re.I)

_PATH_FILE_CACHE = {}

def fix_paths(html: str, prefix: str = "../", src_html: Path | None = None, lang: str = "en") -> str:
    def repl(m):
        attr, quote, val = m.group(1), m.group(2), m.group(3)
        if not val or val.startswith(("http://", "https://", "/", "#", "data:", "mailto:", "tel:", "javascript:", "blob:")):
            return m.group(0)
        if any(tok in val for tok in ("item.", "${", "{{", "+")):
            return m.group(0)
        raw_path, sep, suffix = val.partition("#")
        raw_path, qsep, qsuffix = raw_path.partition("?")
        tail = (qsep + qsuffix) + (sep + suffix)
        clean_val = raw_path.lstrip("./")
        if src_html is not None and clean_val:
            cand_src = (src_html.parent / raw_path).resolve()
            _rp = str(cand_src.resolve())
            _hit = _PATH_FILE_CACHE.get(_rp)
            if _hit is None:
                _hit = cand_src.exists() and cand_src.is_file()
                _PATH_FILE_CACHE[_rp] = _hit
            if _hit:
                try:
                    target_rel = cand_src.relative_to(SRC_ROOT.resolve())
                    out_page_dir = (OUT_ROOT / lang / src_html.relative_to(SRC_ROOT)).parent.resolve()
                    gen_target = (OUT_ROOT / lang / target_rel).resolve()
                    dest = gen_target if gen_target.exists() else cand_src
                    rel_link = os.path.relpath(dest, start=out_page_dir).replace("\\", "/")
                    return attr + "=" + quote + rel_link + tail + quote
                except ValueError:
                    pass
        return attr + "=" + quote + prefix + clean_val + tail + quote
    pat = r'\b(href|src)=([\"\'])([^\"\']+)\2'
    return re.sub(pat, repl, html, flags=re.I)
def set_meta_desc(html: str, desc: str) -> str:
    safe_desc = desc.replace('"', "&quot;")
    def repl_meta(m):
        tag = m.group(0)
        if not re.search(r'\bname=["\']description["\']', tag, flags=re.I):
            return tag
        if re.search(r'\bcontent=', tag, flags=re.I):
            return re.sub(r'\bcontent=(["\'])[^"\']*\1', f'content="{safe_desc}"', tag, count=1, flags=re.I)
        return re.sub(r'\s*/?>$', lambda g: f' content="{safe_desc}"{g.group(0)}', tag)
    return re.sub(r'<meta\b[^>]*>', repl_meta, html, flags=re.I)

def replace_data_i18n_tags(html: str, data: dict, page_stem: str, missing_keys: set, lang: str = "en") -> str:
    pattern = re.compile(r'<([a-zA-Z0-9:-]+)\b([^>]*?\bdata-i18n=["\']([^"\']+)["\'][^>]*)>', re.I)
    pos = 0
    out = []
    while True:
        m = pattern.search(html, pos)
        if not m:
            out.append(html[pos:])
            break
        tag_name = m.group(1)
        open_tag = m.group(0)
        key = m.group(3)
        if tag_name.lower() == "title":
            out.append(html[pos:m.end()])
            pos = m.end()
            continue

        val = get_val(data, key, page_stem, lang)
        if not isinstance(val, str):
            # Clé absente : on conserve la balise et l'attribut data-i18n intacts
            missing_keys.add(key)
            out.append(html[pos:m.end()])
            pos = m.end()
            continue

        open_re = re.compile(rf'<{re.escape(tag_name)}\b[^>]*?(?<!/)>', re.I)
        close_re = re.compile(rf'</{re.escape(tag_name)}\s*>', re.I)
        depth = 1
        scan = m.end()
        close_match = None
        while depth > 0:
            next_close = close_re.search(html, scan)
            if not next_close:
                break
            next_open = open_re.search(html, scan, next_close.start())
            if next_open:
                depth += 1
                scan = next_open.end()
            else:
                depth -= 1
                close_match = next_close
                scan = next_close.end()

        if close_match:
            clean_open = strip_attr(open_tag, "data-i18n")
            out.append(html[pos:m.start()])
            out.append(clean_open)
            out.append(val)
            out.append(close_match.group(0))
            pos = close_match.end()
        else:
            out.append(html[pos:m.end()])
            pos = m.end()
    return "".join(out)

def update_links_seo(html: str, lang: str, page_name: str) -> str:
    canon_url = f"{BASE_URL}/{lang}/{page_name}"
    xdef_url = f"{BASE_URL}/en/{page_name}"

    def repl_link(m):
        tag = m.group(0)
        if re.search(r'\brel=["\']canonical["\']', tag, flags=re.I):
            return re.sub(r'\bhref=(["\'])[^"\']*\1', f'href="{canon_url}"', tag, count=1, flags=re.I)
        m_hl = re.search(r'\bhreflang=["\']([^"\']+)["\']', tag, flags=re.I)
        if m_hl:
            hl = m_hl.group(1).lower()
            target = xdef_url if hl == "x-default" else f"{BASE_URL}/{hl}/{page_name}"
            return re.sub(r'\bhref=(["\'])[^"\']*\1', f'href="{target}"', tag, count=1, flags=re.I)
        return tag

    return re.sub(r'<link\b[^>]*>', repl_link, html, flags=re.I)


def _apply_guides_page_seo(html: str, rel_path: str, lang: str) -> str:
    import json, re
    from pathlib import Path

    if lang in ("fr", "es", "ar"):
        html = re.sub(r'(<html\b[^>]*\blang=["\'])[^"\']*(["\'])', rf'\1{lang}\2', html, count=1, flags=re.I)
        if lang == "ar":
            html = re.sub(r'(<html\b[^>]*\bdir=["\'])ltr(["\'])', r'\1rtl\2', html, count=1, flags=re.I)

    t_dir = Path(f"js/translations/{lang}")
    def _lookup(obj, key_path):
        cur = obj
        for part in key_path.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                return None
        return cur.strip() if isinstance(cur, str) and cur.strip() else None

    m_title = re.search(r'<title\b([^>]*)>([\s\S]*?)</title>', html, flags=re.I)
    key = None
    attrs = ""
    current_title = ""
    if m_title:
        attrs = m_title.group(1)
        current_title = re.sub(r'\s+', ' ', m_title.group(2)).strip()
        mk = re.search(r'\bdata-i18n=["\']([^"\']+)["\']', attrs, flags=re.I)
        if mk:
            key = mk.group(1).strip()

    title_val = None
    if t_dir.exists():
        files = sorted(t_dir.glob("*.json"))
        if key:
            prefix = key.split(".", 1)[0]
            ordered = [t_dir / f"{prefix}.json"] + [f for f in files if f.name != f"{prefix}.json"]
            for f in ordered:
                if not f.exists():
                    continue
                try:
                    data = json.loads(f.read_text(encoding="utf-8", errors="replace"))
                except Exception:
                    continue
                title_val = _lookup(data, key)
                if title_val:
                    break
        if not title_val:
            norm = rel_path.replace("\\", "/").lower()
            sec_map = {
                "experiences/": "experiences_page.seo.title",
                "gastronomy/": "gastronomy_page.seo.title",
                "programmes/": "itineraries_page.seo.title",
                "restaurants/": "restaurants_page.seo.title",
                "riads/": "stays_page.seo.title",
                "transport/": "transport_page.seo.title",
                "guides/": "guides_page.seo.title",
            }
            for seg, k in sec_map.items():
                if f"/{seg}" in norm or norm.startswith(seg):
                    for f in files:
                        try:
                            data = json.loads(f.read_text(encoding="utf-8", errors="replace"))
                        except Exception:
                            continue
                        title_val = _lookup(data, k)
                        if title_val:
                            break
                    break

    final_title = (title_val or current_title).strip()
    if final_title:
        safe = final_title.replace("&amp;", "&").replace("&", "&amp;")
        if m_title:
            clean_attrs = re.sub(r'\s+data-i18n=["\'][^"\']*["\']', "", attrs, flags=re.I)
            html = html[:m_title.start()] + f"<title{clean_attrs}>{safe}</title>" + html[m_title.end():]
        else:
            html = re.sub(r'(<head\b[^>]*>)', rf'\1\n  <title>{safe}</title>', html, count=1, flags=re.I)
    return html
def build_one(src_html: Path, lang: str):
    if "/blog/" in src_html.as_posix() and src_html.name != "index.html":
        return set()
    page_stem = src_html.stem
    page_name = src_html.name
    data = load_page_data(lang, page_stem)
    html = src_html.read_text(encoding="utf-8", errors="ignore")
    dir_val = "rtl" if lang == "ar" else "ltr"
    missing = set()

    def repl_html(m):
        tag = m.group(0)
        if re.search(r'\blang=', tag, flags=re.I):
            tag = re.sub(r'\blang=["\'][^"\']*["\']', f'lang="{lang}"', tag, flags=re.I)
        else:
            tag = tag[:-1] + f' lang="{lang}">'
        if re.search(r'\bdir=', tag, flags=re.I):
            tag = re.sub(r'\bdir=["\'][^"\']*["\']', f'dir="{dir_val}"', tag, flags=re.I)
        else:
            tag = tag[:-1] + f' dir="{dir_val}">'
    seo_key = f"{page_stem}.seo.title" if page_stem.endswith("_page") else f"{page_stem}_page.seo.title"
    title_val = (
        get_val(data, seo_key, page_stem, lang)
        or get_val(data, f"{page_stem}_page.seo.title", page_stem, lang)
        or get_val(data, "seo.title", page_stem, lang)
        or (data.get("seo", {}).get("title") if isinstance(data.get("seo"), dict) else None)
    )
    if isinstance(title_val, str):
        safe_title = title_val.replace("&", "&amp;")
        def repl_title(m):
            t_open = strip_attr(m.group(1), "data-i18n")
            return f"{t_open}{safe_title}{m.group(3)}"
        if re.search(r'<title\b[^>]*>[\s\S]*?</title>', html, flags=re.I):
            html = re.sub(r'(<title\b[^>]*>)([\s\S]*?)(</title>)', repl_title, html, count=1, flags=re.I)

    html = replace_data_i18n_tags(html, data, page_stem, missing, lang)
    _seo_title = title_val if isinstance(title_val, str) and title_val.strip() else None
    if not _seo_title and isinstance(data, dict):
        _gp = data.get("guides_page")
        if isinstance(_gp, dict):
            _seo = _gp.get("seo")
            if isinstance(_seo, dict) and isinstance(_seo.get("title"), str):
                _seo_title = _seo["title"].strip()
    if not _seo_title:
        _p = Path(f"js/translations/{lang}/{page_stem}_page.json")
        if _p.exists():
            try:
                _d = json.loads(_p.read_text(encoding="utf-8", errors="ignore"))
                _seo_title = (((_d.get(f"{page_stem}_page") or {}).get("seo") or {}).get("title") or "").strip()
            except Exception:
                _seo_title = ""
    if _seo_title:
        _safe = _seo_title.replace("&", "&amp;")
        def _set_title(m_t):
            open_tag = strip_attr(m_t.group(1), "data-i18n")
            return f"{open_tag}{_safe}{m_t.group(3)}"
        html = re.sub(r'(<title\b[^>]*>)([\s\S]*?)(</title>)', _set_title, html, count=1, flags=re.I)
    _seo_title = title_val if isinstance(title_val, str) and title_val.strip() else None
    if not _seo_title and isinstance(data, dict):
        _gp = data.get("guides_page")
        if isinstance(_gp, dict):
            _seo = _gp.get("seo")
            if isinstance(_seo, dict) and isinstance(_seo.get("title"), str):
                _seo_title = _seo["title"].strip()
    if not _seo_title:
        _p = Path(f"js/translations/{lang}/{page_stem}_page.json")
        if _p.exists():
            try:
                _d = json.loads(_p.read_text(encoding="utf-8", errors="ignore"))
                _seo_title = (((_d.get(f"{page_stem}_page") or {}).get("seo") or {}).get("title") or "").strip()
            except Exception:
                _seo_title = ""
    if _seo_title:
        _safe = _seo_title.replace("&", "&amp;")
        def _set_title(m_t):
            open_tag = strip_attr(m_t.group(1), "data-i18n")
            return f"{open_tag}{_safe}{m_t.group(3)}"
        html = re.sub(r'(<title\b[^>]*>)([\s\S]*?)(</title>)', _set_title, html, count=1, flags=re.I)

    def repl_attr(m):
        tag = m.group(0)
        m_attr = re.search(r'\bdata-i18n-attr=["\']([^"\']+)["\']', tag, flags=re.I)
        if not m_attr:
            return tag
        all_resolved = True
        for pair in [x.strip() for x in m_attr.group(1).split(",") if ":" in x]:
            attr_name, key = [p.strip() for p in pair.split(":", 1)]
            val = get_val(data, key, page_stem, lang)
            if isinstance(val, str):
                safe_val = val.replace('"', "&quot;")
                if re.search(rf'\b{re.escape(attr_name)}=', tag, flags=re.I):
                    tag = re.sub(rf'\b{re.escape(attr_name)}=(["\'])[^"\']*\1', f'{attr_name}="{safe_val}"', tag, flags=re.I)
                else:
                    tag = re.sub(r'\s*/?>$', lambda g: f' {attr_name}="{safe_val}"{g.group(0)}', tag)
            else:
                missing.add(key)
                all_resolved = False
        return strip_attr(tag, "data-i18n-attr") if all_resolved else tag
    html = re.sub(r'<[^>]*\bdata-i18n-attr=["\'][^"\']+["\'][^>]*/?>', repl_attr, html, flags=re.I)

    desc_val = (
        get_val(data, f"{page_stem}_page.seo.description", page_stem, lang)
        or get_val(data, "seo.description", page_stem, lang)
        or get_val(data, "seo.desc", page_stem, lang)
    )
    if isinstance(desc_val, str):
        html = set_meta_desc(html, desc_val)

    rel_path = src_html.relative_to(SRC_ROOT)
    depth = len(rel_path.parts)
    prefix = "../" * depth

    html = update_links_seo(html, lang, str(rel_path))
    html = fix_paths(html, prefix, src_html=src_html, lang=lang)

    out_file = OUT_ROOT / lang / rel_path
    out_file.parent.mkdir(parents=True, exist_ok=True)
    # --- apply localized guides seo before write ---
    html = _apply_guides_page_seo(html, str(out_file), lang)
    out_file.write_text(html, encoding="utf-8")
    return sorted(missing)

if __name__ == "__main__":
    pages = discover_pages()
    by_lang = {l: set() for l in LANGS}
    for p in pages:
        for l in LANGS:
            by_lang[l].update(build_one(p, l))

    report_path = OUT_ROOT / "missing_keys_report.json"
    report_path.write_text(
        json.dumps({l: sorted(v) for l, v in by_lang.items()}, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"Pages générées : {len(pages)} x {len(LANGS)} langues -> {OUT_ROOT}")
    for l in LANGS:
        print(f"  [{l}] clés uniques manquantes : {len(by_lang[l])}")
    print(f"Rapport sauvegardé dans : {report_path}")
