import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("en", "fr", "es", "ar")

def main() -> int:
    # 1. Syntaxe Python de build_blog.py
    subprocess.run([sys.executable, "-m", "py_compile", str(ROOT / "build_blog.py")], check=True)

    # 2. Validité JSON de toutes les traductions
    json_count = 0
    for lang in LANGS:
        t_dir = ROOT / "js/translations" / lang
        for p in sorted(t_dir.glob("*.json")):
            json.loads(p.read_text(encoding="utf-8"))
            json_count += 1

    # 3. Aucun HTML échappé ni balises SEO manquantes dans les pages générées
    escaped = []
    missing_seo = []
    page_count = 0
    for lang in LANGS:
        b_dir = ROOT / lang / "blog"
        for p in sorted(b_dir.glob("*.html")):
            page_count += 1
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"&lt;(?:a|strong|em|b|i|br)\b", txt):
                escaped.append(str(p.relative_to(ROOT)))
            if 'rel="canonical"' not in txt or 'hreflang="x-default"' not in txt:
                missing_seo.append(str(p.relative_to(ROOT)))

    if escaped:
        print("ERREUR HTML échappé:", escaped[:10], file=sys.stderr)
        return 1
    if missing_seo:
        print("ERREUR SEO (canonical/hreflang):", missing_seo[:10], file=sys.stderr)
        return 1

    print(f"OK: build_blog.py compilé | {json_count} JSON valides | {page_count} pages blog vérifiées")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

# Garde-fou <title> blog (anti-placeholder et anti-double-échappement)
import re as _re_g
_bad_titles = []
for _l in ("ar", "fr", "es", "en"):
    _b = ROOT / _l / "blog"
    if not _b.exists():
        continue
    for _fp in sorted(_b.glob("*.html")):
        if _fp.name == "index.html":
            continue
        _m = _re_g.search(r"<title\b[^>]*>(.*?)</title>", _fp.read_text(encoding="utf-8", errors="ignore"), flags=_re_g.S | _re_g.I)
        _raw = _m.group(1) if _m else ""
        if not _raw.strip() or "Morocco Travel Blog: Guides, Tips" in _raw or "&amp;amp;" in _raw:
            _bad_titles.append(f"{_l}/blog/{_fp.name}: {_raw[:80]}")
if _bad_titles:
    print("ERREUR SEO (<title> blog):", _bad_titles[:10], file=sys.stderr)
    raise SystemExit(1)
