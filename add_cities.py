from pathlib import Path

# 1. js/search.js
search_path = Path("js/search.js")
if search_path.exists():
    txt = search_path.read_text(encoding="utf-8")
    target = '{ name: "Rabat",'
    addition = (
        '{ name: "Kenitra", arabicName: "القنيطرة", type: "Ville", url: "kenitra.html", '
        'tags: ["kenitra", "gharba", "atlantic", "mehdiya", "lac sidi boughaba", "القنيطرة", "المهدية"] },\n'
        '    { name: "Sale", arabicName: "سلا", type: "Ville", url: "sale.html", '
        'tags: ["sale", "salé", "bouregreg", "atlantic", "medina", "سلا"] },\n    '
    )
    if '"Kenitra"' not in txt and target in txt:
        search_path.write_text(txt.replace(target, addition + target, 1), encoding="utf-8")
        print("OK: js/search.js")

# 2. index.html & destinations.html (carte Leaflet)
for html_file in ["index.html", "destinations.html"]:
    p = Path(html_file)
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8")

    cities_anchor = "'rabat':[34.0209,-6.8416,'Rabat','Rabat','Rabat','الرباط'],"
    cities_extra = (
        "\n        'kenitra':[34.2610,-6.5802,'Kenitra','Kénitra','Kenitra','القنيطرة'],"
        "\n        'sale':[34.0531,-6.7985,'Sale','Salé','Salé','سلا'],"
    )
    if "'kenitra':" not in txt and cities_anchor in txt:
        txt = txt.replace(cities_anchor, cities_anchor + cities_extra, 1)

    left_anchor = "'casablanca','rabat',"
    left_extra = "'sale','kenitra',"
    if "'kenitra'" not in txt and left_anchor in txt:
        txt = txt.replace(left_anchor, left_anchor + left_extra, 1)

    p.write_text(txt, encoding="utf-8")
    print(f"OK: {html_file}")
