from pathlib import Path

# 1. js/search.js
search_path = Path("js/search.js")
if search_path.exists():
    txt = search_path.read_text(encoding="utf-8")
    target = '{ name: "Dakhla",'
    addition = (
        '{ name: "Boujdour", arabicName: "بوجدور", type: "Ville", url: "boujdour.html", '
        'tags: ["boujdour", "bojador", "atlantic", "sahara", "southern provinces", "بوجدور"] },\n    '
    )
    if '"Boujdour"' not in txt and target in txt:
        search_path.write_text(txt.replace(target, addition + target, 1), encoding="utf-8")
        print("OK: js/search.js")

# 2. index.html & destinations.html (carte Leaflet)
# Coordonnées approximatives de Boujdour : [26.1267, -14.4846]
for html_file in ["index.html", "destinations.html"]:
    p = Path(html_file)
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8")

    cities_anchor = "'laayoune':"
    cities_extra = "'boujdour':[26.1267,-14.4846,'Boujdour','Boujdour','Boujdour','بوجدور'],\n        "
    if "'boujdour':" not in txt and cities_anchor in txt:
        txt = txt.replace(cities_anchor, cities_extra + cities_anchor, 1)

    left_anchor = "'laayoune',"
    left_extra = "'boujdour',"
    if "'boujdour'" not in txt and left_anchor in txt:
        txt = txt.replace(left_anchor, left_anchor + left_extra, 1)

    p.write_text(txt, encoding="utf-8")
    print(f"OK: {html_file} (carte)")

# 3. Carte dans destinations.html
dest_path = Path("destinations.html")
if dest_path.exists():
    txt = dest_path.read_text(encoding="utf-8")
    anchor = '<!-- Laayoune -->'
    if anchor not in txt:
        anchor = '<!-- Dakhla -->'
    card = """<!-- Boujdour -->
<a class="city-card block group relative h-80 rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition duration-300" data-region="atlantic desert" href="boujdour.html">
<img alt="Boujdour Atlantic coast and desert horizon in Morocco" class="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition duration-500" src="images/home/city-boujdour.webp" loading="lazy"/>
<div class="absolute inset-0 bg-gradient-to-t from-sombre/80 via-transparent to-transparent"></div>
<div class="absolute bottom-5 left-5 right-5 text-white">
<span class="text-xs text-sable font-bold uppercase tracking-wider" data-i18n="cities.boujdour.tag">Atlantic Coast</span>
<h3 class="text-xl font-bold" data-i18n="cities.boujdour.name">Boujdour</h3>
<p class="text-xs text-white/80 mt-1" data-i18n="cities.boujdour.desc">Atlantic waves, cape lighthouse &amp; desert horizon</p>
</div>
</a>

"""
    if 'href="boujdour.html"' not in txt and anchor in txt:
        dest_path.write_text(txt.replace(anchor, card + anchor, 1), encoding="utf-8")
        print("OK: destinations.html (carte)")
