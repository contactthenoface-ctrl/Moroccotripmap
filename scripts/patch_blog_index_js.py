from pathlib import Path
import re

path = Path.home() / "Moroccotripmap" / "scripts" / "build_blog_index.py"
code = path.read_text(encoding="utf-8")

old_block = """    const curLang = document.getElementById("current-lang");
    if (curLang) curLang.textContent = data.label;"""

new_block = """    const curLang = document.getElementById("current-lang") || document.getElementById("current-lang-label");
    if (curLang) curLang.textContent = data.label;

    const NAV_I18N = {
      fr: {
        "nav.destinations": "Destinations",
        "nav.cities": "Villes & Destinations",
        "nav.categories": "Catégories",
        "nav.blog": "Blog",
        "nav.contact": "Contact",
        "nav.cat_stays": "Hébergements & Riads",
        "nav.cat_gastronomy": "Gastronomie",
        "nav.cat_experiences": "Expériences",
        "nav.cat_museums": "Monuments & Musées",
        "nav.cat_transport": "Transport & Location",
        "nav.cat_itineraries": "Itinéraires",
        "nav.cat_guides": "Guides de voyage"
      },
      en: {
        "nav.destinations": "Destinations",
        "nav.cities": "Cities & Destinations",
        "nav.categories": "Categories",
        "nav.blog": "Blog",
        "nav.contact": "Contact",
        "nav.cat_stays": "Stays & Riads",
        "nav.cat_gastronomy": "Gastronomy",
        "nav.cat_experiences": "Experiences",
        "nav.cat_museums": "Monuments & Museums",
        "nav.cat_transport": "Transport & Rental",
        "nav.cat_itineraries": "Itineraries",
        "nav.cat_guides": "Travel Guides"
      },
      es: {
        "nav.destinations": "Destinos",
        "nav.cities": "Ciudades y Destinos",
        "nav.categories": "Categorías",
        "nav.blog": "Blog",
        "nav.contact": "Contacto",
        "nav.cat_stays": "Alojamientos y Riads",
        "nav.cat_gastronomy": "Gastronomía",
        "nav.cat_experiences": "Experiencias",
        "nav.cat_museums": "Monumentos y Museos",
        "nav.cat_transport": "Transporte y Alquiler",
        "nav.cat_itineraries": "Itinerarios",
        "nav.cat_guides": "Guías de viaje"
      },
      ar: {
        "nav.destinations": "الوجهات",
        "nav.cities": "المدن والوجهات",
        "nav.categories": "التصنيفات",
        "nav.blog": "المدونة",
        "nav.contact": "اتصل بنا",
        "nav.cat_stays": "الإقامة والرياض",
        "nav.cat_gastronomy": "المطبخ",
        "nav.cat_experiences": "التجارب",
        "nav.cat_museums": "المعالم والمتاحف",
        "nav.cat_transport": "النقل والكراء",
        "nav.cat_itineraries": "البرامج",
        "nav.cat_guides": "أدلة السفر"
      }
    };
    const dict = NAV_I18N[data.lang] || NAV_I18N.fr;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (dict[k]) el.textContent = dict[k];
    });

    window.toggleMobileCategories = function () {
      const dd = document.getElementById("mobile-categories-dropdown");
      const btn = document.getElementById("mobile-categories-btn");
      const arrow = document.getElementById("categories-arrow");
      if (!dd) return;
      const hidden = dd.classList.toggle("hidden");
      if (btn) btn.setAttribute("aria-expanded", String(!hidden));
      if (arrow) arrow.classList.toggle("rotate-180", !hidden);
    };

    const catContainer = document.getElementById("categories-menu-container");
    const catDd = document.getElementById("categories-menu-dropdown");
    if (catContainer && catDd) {
      document.addEventListener("click", (e) => {
        if (!catContainer.contains(e.target)) catDd.classList.add("hidden");
      });
    }"""

assert old_block in code, "Bloc cible non trouvé"
code = code.replace(old_block, new_block, 1)
path.write_text(code, encoding="utf-8")
print("Patched OK")
