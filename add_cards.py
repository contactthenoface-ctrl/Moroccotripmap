from pathlib import Path

p = Path("destinations.html")
if p.exists():
    txt = p.read_text(encoding="utf-8")
    anchor = '<!-- Rabat -->'
    cards = """<!-- Kenitra -->
<a class="city-card block group relative h-80 rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition duration-300" data-region="atlantic" href="kenitra.html">
<img alt="Kenitra and Atlantic coast in Morocco" class="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition duration-500" src="images/home/city-kenitra.webp" loading="lazy"/>
<div class="absolute inset-0 bg-gradient-to-t from-sombre/80 via-transparent to-transparent"></div>
<div class="absolute bottom-5 left-5 right-5 text-white">
<span class="text-xs text-sable font-bold uppercase tracking-wider" data-i18n="cities.kenitra.tag">Atlantic Coast</span>
<h3 class="text-xl font-bold" data-i18n="cities.kenitra.name">Kenitra</h3>
<p class="text-xs text-white/80 mt-1" data-i18n="cities.kenitra.desc">Mehdiya beaches, Sebou river &amp; Sidi Boughaba</p>
</div>
</a>

<!-- Sale -->
<a class="city-card block group relative h-80 rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition duration-300" data-region="atlantic" href="sale.html">
<img alt="Sale medina and Bouregreg coast in Morocco" class="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition duration-500" src="images/home/city-sale.webp" loading="lazy"/>
<div class="absolute inset-0 bg-gradient-to-t from-sombre/80 via-transparent to-transparent"></div>
<div class="absolute bottom-5 left-5 right-5 text-white">
<span class="text-xs text-sable font-bold uppercase tracking-wider" data-i18n="cities.sale.tag">Atlantic Coast</span>
<h3 class="text-xl font-bold" data-i18n="cities.sale.name">Sale</h3>
<p class="text-xs text-white/80 mt-1" data-i18n="cities.sale.desc">Historic medina, crafts &amp; Bouregreg waterfront</p>
</div>
</a>

"""
    if 'href="kenitra.html"' not in txt and anchor in txt:
        p.write_text(txt.replace(anchor, cards + anchor, 1), encoding="utf-8")
        print("OK: cartes ajoutées dans destinations.html")
