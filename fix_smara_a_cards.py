import json
import re
from pathlib import Path

PLACES_7 = [
    (
        "zaouia-ma-el-ainin",
        "images/smara/zaouia-ma-el-ainin.webp",
        "Heritage",
        "Zaouia of Sheikh Ma El Ainin",
        "Historic spiritual and scholarly landmark tied to the founding of Smara in 1898.",
        "Smara",
    ),
    (
        "ma-el-ainin-mosque-remains",
        "images/smara/ma-el-ainin-mosque-remains.webp",
        "History",
        "Remains of Ma El Ainin Mosque",
        "Historic stone foundations and walls linked to early Smara.",
        "Smara",
    ),
    (
        "hassani-architecture-kasbahs",
        "images/smara/hassani-architecture-kasbahs.webp",
        "Architecture",
        "Hassani Architecture & Historic Kasbahs",
        "Earthen and stone fortifications, Saharan facades and defensive heritage.",
        "Smara",
    ),
    (
        "rock-engravings-archaeology",
        "images/smara/rock-engravings-archaeology.webp",
        "Archaeology",
        "Rock Engravings & Archaeological Sites",
        "Prehistoric and Saharan stone carvings across the wider Smara province.",
        "Smara Province",
    ),
    (
        "gour-el-berat",
        "images/smara/gour-el-berat.webp",
        "Landmark",
        "Gour El Berat",
        "Distinctive desert butte and natural landmark in the Smara landscape.",
        "Smara",
    ),
    (
        "desert-landscapes-regs-dunes-reserves",
        "images/smara/desert-landscapes-regs-dunes-reserves.webp",
        "Nature",
        "Desert Landscapes (Regs, Dunes & Reserves)",
        "Gravel regs, sand patches and protected desert ecosystems around Smara.",
        "Smara Province",
    ),
    (
        "laghchiwate",
        "images/smara/laghchiwate.webp",
        "Rock Art",
        "Laghchiwate",
        "Extensive rock engraving area on bluish-grey marble slabs southwest of Smara.",
        "SW of Smara",
    ),
]

for _, img_rel, _, _, _, _ in PLACES_7:
    fp = Path(img_rel)
    fp.parent.mkdir(parents=True, exist_ok=True)
    if not fp.exists():
        fp.touch()

p_html = Path("smara.html")
html = p_html.read_text(encoding="utf-8")

new_cards = []
for slug, img, tag, title, desc, area in PLACES_7:
    new_cards.append(f"""<a id="place-{slug}" href="#place-{slug}" class="group bg-white rounded-2xl overflow-hidden shadow-sm border border-sable/20 hover:shadow-md transition flex flex-col">
  <div class="relative h-44 overflow-hidden">
    <img alt="{title}" data-i18n-alt="smara_page.places.{slug}.title" class="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition duration-500" loading="lazy" onerror="this.onerror=null; this.src='images/home/city-smara.webp';" src="{img}"/>
    <span class="absolute top-3 left-3 text-xs font-semibold bg-vert/90 text-white px-2.5 py-1 rounded-full" data-i18n="smara_page.places.{slug}.tag">{tag}</span>
  </div>
  <div class="p-4 flex flex-col flex-1">
    <h3 class="text-base font-bold text-sombre" data-i18n="smara_page.places.{slug}.title">{title}</h3>
    <p class="text-sm text-sombre/70 mt-1 flex-1" data-i18n="smara_page.places.{slug}.desc">{desc}</p>
    <span class="text-xs font-semibold text-terre mt-3 inline-block">{area}</span>
  </div>
</a>""")

# Remplacer le bloc de cartes <a id="place-..."> autour de smara_page.places.
m_start = re.search(r'<a\b[^>]*\bid="place-[^"]+"[^>]*>', html)
if not m_start:
    raise RuntimeError("Aucune carte <a id=\"place-...\"> trouvée dans smara.html")

start_idx = m_start.start()
# Trouver la fin de la grille qui contient ces cartes <a id="place-...">
rest = html[start_idx:]
# On avance carte par carte tant qu'on a des <a id="place-... ou des balises de carte en grille
last_a_end = 0
pos = 0
while True:
    m_a = re.search(r'<a\b[^>]*>.*?</a>', rest[pos:], flags=re.DOTALL)
    if not m_a:
        break
    a_block = m_a.group(0)
    # Arrêter si on sort des cartes de lieux (ex: section stays ou eat)
    if "smara_page.places." not in a_block and "data-i18n=\"smara_page.places" not in a_block and "id=\"place-" not in a_block:
        break
    last_a_end = pos + m_a.end()
    pos += m_a.end()

if last_a_end <= 0:
    raise RuntimeError("Impossible de délimiter la fin de la grille des cartes de lieux")

html = html[:start_idx] + "\n\n".join(new_cards) + rest[last_a_end:]
p_html.write_text(html, encoding="utf-8")
print("OK: cartes de lieux remplacées dans smara.html")

# Mettre à jour les 4 smara_page.json avec les clés smara_page.places.<slug>.*
JSON_DATA = {
    "en": {
        "zaouia-ma-el-ainin": ("Heritage", "Zaouia of Sheikh Ma El Ainin", "Historic spiritual and scholarly landmark tied to the founding of Smara in 1898."),
        "ma-el-ainin-mosque-remains": ("History", "Remains of Ma El Ainin Mosque", "Historic stone foundations and walls linked to early Smara."),
        "hassani-architecture-kasbahs": ("Architecture", "Hassani Architecture & Historic Kasbahs", "Earthen and stone fortifications, Saharan facades and defensive heritage."),
        "rock-engravings-archaeology": ("Archaeology", "Rock Engravings & Archaeological Sites", "Prehistoric and Saharan stone carvings across the wider Smara province."),
        "gour-el-berat": ("Landmark", "Gour El Berat", "Distinctive desert butte and natural landmark in the Smara landscape."),
        "desert-landscapes-regs-dunes-reserves": ("Nature", "Desert Landscapes (Regs, Dunes & Reserves)", "Gravel regs, sand patches and protected desert ecosystems around Smara."),
        "laghchiwate": ("Rock Art", "Laghchiwate", "Extensive rock engraving area on bluish-grey marble slabs southwest of Smara."),
    },
    "fr": {
        "zaouia-ma-el-ainin": ("Patrimoine", "Zaouïa de Cheikh Ma El Aïnin", "Lieu spirituel et savant fondateur lié à l'histoire de Smara depuis 1898."),
        "ma-el-ainin-mosque-remains": ("Histoire", "Vestiges de la mosquée de Ma El Aïnin", "Fondations et murs anciens témoins des débuts de Smara."),
        "hassani-architecture-kasbahs": ("Architecture", "Architecture hassanie et kasbahs historiques", "Ouvrages défensifs, façades sahariennes et mémoire bâtie."),
        "rock-engravings-archaeology": ("Archéologie", "Gravures rupestres et sites archéologiques", "Gravures sur pierre et traces anciennes dans la province de Smara."),
        "gour-el-berat": ("Repère naturel", "Gour El Berat", "Butte témoin et repère visuel marquant des environs de Smara."),
        "desert-landscapes-regs-dunes-reserves": ("Nature", "Paysages du désert (regs, dunes et réserves)", "Regs de cailloux, zones sableuses et milieux arides autour de Smara."),
        "laghchiwate": ("Art rupestre", "Laghchiwate", "Grand site de gravures rupestres sur dalles de marbre gris-bleu au sud-ouest de Smara."),
    },
    "es": {
        "zaouia-ma-el-ainin": ("Patrimonio", "Zauía del Jeque Ma El Ainin", "Espacio espiritual y de saber ligado a la fundación de Smara en 1898."),
        "ma-el-ainin-mosque-remains": ("Historia", "Vestigios de la mezquita de Ma El Ainin", "Restos y muros históricos vinculados a los orígenes de Smara."),
        "hassani-architecture-kasbahs": ("Arquitectura", "Arquitectura hasaní y kasbas históricas", "Fortificaciones, fachadas saharianas y patrimonio construido."),
        "rock-engravings-archaeology": ("Arqueología", "Grabados rupestres y sitios arqueológicos", "Arte rupestre y huellas históricas en la provincia de Smara."),
        "gour-el-berat": ("Hito natural", "Gour El Berat", "Cerro testigo y referencia visual destacada en el entorno de Smara."),
        "desert-landscapes-regs-dunes-reserves": ("Naturaleza", "Paisajes del desierto (regs, dunas y reservas)", "Regs pedregosos, zonas de arena y entornos áridos cerca de Smara."),
        "laghchiwate": ("Arte rupestre", "Laghchiwate", "Amplio sitio de grabados rupestres sobre losas de mármol gris azulado al suroeste de Smara."),
    },
    "ar": {
        "zaouia-ma-el-ainin": ("تراث", "زاوية الشيخ ماء العينين", "معلم روحي وعلمي تاريخي مرتبط بتأسيس مدينة السمارة سنة 1898."),
        "ma-el-ainin-mosque-remains": ("تاريخ", "آثار مسجد الشيخ ماء العينين", "بقايا وجدران تاريخية توثق للبدايات الأولى لمدينة السمارة."),
        "hassani-architecture-kasbahs": ("عمارة", "العمارة الحسّانية والقصبات التاريخية", "منشآت دفاعية وواجهات صحراوية وتراث عمراني عريق."),
        "rock-engravings-archaeology": ("آثار", "النقوش الصخرية والمواقع الأثرية", "نقوش حجرية وشواهد أثرية ممتدة في إقليم السمارة."),
        "gour-el-berat": ("معلم طبيعي", "كور البرات (Gour El Berat)", "مرتفع صخري وعلامة بارزة في مشهد السمارة الصحراوي."),
        "desert-landscapes-regs-dunes-reserves": ("طبيعة", "مناظر الصحراء (الرق والكثبان والمحميات)", "رقوق حصوية ومجالات رملية وبيئات جافة في محيط السمارة."),
        "laghchiwate": ("فن صخري", "الغشيوات (Laghchiwate)", "موقع واسع للنقوش الصخرية على ألواح الرخام الرمادي المزرق جنوب غرب السمارة."),
    },
}

for lang, entries in JSON_DATA.items():
    p_json = Path("js/translations") / lang / "smara_page.json"
    if not p_json.exists():
        continue
    data = json.loads(p_json.read_text(encoding="utf-8"))
    for slug, (tag, title, desc) in entries.items():
        data[f"smara_page.places.{slug}.tag"] = tag
        data[f"smara_page.places.{slug}.title"] = title
        data[f"smara_page.places.{slug}.desc"] = desc
    p_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OK JSON :", p_json)
