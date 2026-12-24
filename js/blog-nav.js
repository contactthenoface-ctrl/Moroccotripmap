(function () {
  if (window.__mtmBlogNavReady) return;
  window.__mtmBlogNavReady = true;

  const LABELS = { fr: "FR", en: "EN", es: "ES", ar: "AR" };

  const FOOTER_I18N = {
    fr: {
      "footer.about_text": "Découvrir. Planifier. Vivre le Maroc. Le guide culturel et répertoire touristique de référence pour explorer le Maroc.",
      "footer.recommended_title": "Pages recommandées",
      "footer.link_marrakech": "Guide Marrakech",
      "footer.link_fes": "Guide Fès",
      "footer.link_sidi_ifni": "Sidi Ifni Côte sauvage",
      "footer.link_tiznit": "Tiznit Cité d'argent",
      "footer.link_agadir": "Agadir Soleil & Plage",
      "footer.link_chefchaouen": "Chefchaouen Perle bleue",
      "footer.link_casablanca": "Guide Casablanca",
      "footer.link_blog": "Blog & Conseils voyage",
      "footer.link_all_destinations": "Toutes les destinations →",
      "footer.categories_title": "Catégories",
      "footer.link_stays": "Riads & Hôtels authentiques",
      "footer.link_restaurants": "Gastronomie marocaine",
      "footer.link_experiences": "Désert & Activités",
      "footer.link_transport": "Transport & Location",
      "footer.link_itineraries": "Circuits & Itinéraires",
      "footer.connect_title": "Suivez-nous",
      "footer.youtube_text": "Retrouvez nos guides vidéo sur YouTube :",
      "footer.copyright": "© MoroccoTripMap. Tous droits réservés."
    },
    en: {
      "footer.about_text": "Discover. Plan. Experience Morocco. The premier tourism directory and cultural travel guide for visitors exploring Morocco.",
      "footer.recommended_title": "Recommended Pages",
      "footer.link_marrakech": "Marrakech Travel Guide",
      "footer.link_fes": "Fes Travel Guide",
      "footer.link_sidi_ifni": "Sidi Ifni Wild Coast",
      "footer.link_tiznit": "Tiznit Silver City",
      "footer.link_agadir": "Agadir Sun & Beach",
      "footer.link_chefchaouen": "Chefchaouen Blue Pearl",
      "footer.link_casablanca": "Casablanca Guide",
      "footer.link_blog": "Travel Blog & Tips",
      "footer.link_all_destinations": "All Destinations →",
      "footer.categories_title": "Travel Categories",
      "footer.link_stays": "Authentic Riads & Hotels",
      "footer.link_restaurants": "Moroccan Gastronomy & Food",
      "footer.link_experiences": "Desert Tours & Activities",
      "footer.link_transport": "Transport & Rental Cars",
      "footer.link_itineraries": "Circuits & Itineraries",
      "footer.connect_title": "Connect",
      "footer.youtube_text": "Follow our YouTube channel for video travel guides:",
      "footer.copyright": "© MoroccoTripMap. All rights reserved."
    },
    es: {
      "footer.about_text": "Descubre. Planifica. Vive Marruecos. La guía cultural y directorio turístico de referencia para viajar por Marruecos.",
      "footer.recommended_title": "Páginas recomendadas",
      "footer.link_marrakech": "Guía de Marrakech",
      "footer.link_fes": "Guía de Fez",
      "footer.link_sidi_ifni": "Sidi Ifni Costa salvaje",
      "footer.link_tiznit": "Tiznit Ciudad de la plata",
      "footer.link_agadir": "Agadir Sol y playa",
      "footer.link_chefchaouen": "Chefchaouen Perla azul",
      "footer.link_casablanca": "Guía de Casablanca",
      "footer.link_blog": "Blog y consejos de viaje",
      "footer.link_all_destinations": "Todos los destinos →",
      "footer.categories_title": "Categorías",
      "footer.link_stays": "Riads y hoteles auténticos",
      "footer.link_restaurants": "Gastronomía marroquí",
      "footer.link_experiences": "Desierto y actividades",
      "footer.link_transport": "Transporte y alquiler",
      "footer.link_itineraries": "Circuitos e itinerarios",
      "footer.connect_title": "Conecta",
      "footer.youtube_text": "Sigue nuestro canal de YouTube para guías en vídeo:",
      "footer.copyright": "© MoroccoTripMap. Todos los derechos reservados."
    },
    ar: {
      "footer.about_text": "اكتشف. خطط. عش المغرب. الدليل السياحي والثقافي لاستكشاف المدن والتجارب المغربية.",
      "footer.recommended_title": "صفحات مقترحة",
      "footer.link_marrakech": "دليل مراكش",
      "footer.link_fes": "دليل فاس",
      "footer.link_sidi_ifni": "سيدي إفني الساحل",
      "footer.link_tiznit": "تيزنيت مدينة الفضة",
      "footer.link_agadir": "أكادير الشمس والبحر",
      "footer.link_chefchaouen": "شفشاون الجوهرة الزرقاء",
      "footer.link_casablanca": "دليل الدار البيضاء",
      "footer.link_blog": "المدونة ونصائح السفر",
      "footer.link_all_destinations": "جميع الوجهات ←",
      "footer.categories_title": "التصنيفات",
      "footer.link_stays": "رياضات وفنادق أصيلة",
      "footer.link_restaurants": "المطبخ المغربي",
      "footer.link_experiences": "الصحراء والأنشطة",
      "footer.link_transport": "النقل وكراء السيارات",
      "footer.link_itineraries": "مسارات وبرامج",
      "footer.connect_title": "تابعنا",
      "footer.youtube_text": "تابع قناتنا على يوتيوب لأدلة الفيديو:",
      "footer.copyright": "© MoroccoTripMap. جميع الحقوق محفوظة."
    }
  };

  function getBlogMeta() {
    const el = document.getElementById("mtm-blog-data");
    if (el) {
      try {
        const parsed = JSON.parse(el.textContent || "{}");
        if (parsed.lang) {
          return {
            lang: parsed.lang,
            base: (parsed.base || (location.pathname.includes("/Moroccotripmap") ? "/Moroccotripmap" : "")).replace(/\/+$/, "")
          };
        }
      } catch (_) {}
    }
    const m = location.pathname.match(/\/(fr|en|es|ar)\/blog\//);
    return {
      lang: m ? m[1] : "fr",
      base: location.pathname.includes("/Moroccotripmap") ? "/Moroccotripmap" : ""
    };
  }

  function syncLangUI(lang) {
    const labelEl = document.getElementById("current-lang-label");
    if (labelEl && LABELS[lang]) labelEl.textContent = LABELS[lang];
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

    const dict = FOOTER_I18N[lang];
    if (!dict) return;
    document.querySelectorAll("footer [data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (!key || !dict[key]) return;
      if (el.children.length === 0) {
        el.textContent = dict[key];
      }
    });
  }

  window.toggleMobileCategories = function () {
    const dd = document.getElementById("mobile-categories-dropdown");
    const btn = document.getElementById("mobile-categories-btn");
    const arrow = document.getElementById("categories-arrow");
    if (!dd) return;
    const isHidden = dd.classList.toggle("hidden");
    if (btn) btn.setAttribute("aria-expanded", String(!isHidden));
    if (arrow) arrow.classList.toggle("rotate-180", !isHidden);
  };

  document.addEventListener("DOMContentLoaded", function () {
    syncLangUI(getBlogMeta().lang);
  });
  syncLangUI(getBlogMeta().lang);

  document.addEventListener("click", function (e) {
    const langBtn = e.target.closest("#lang-menu-button");
    const langDrop = document.getElementById("lang-menu-dropdown");
    const mobBtn = e.target.closest("#mobile-menu-button");
    const mobMenu = document.getElementById("mobile-menu");
    const langChoice = e.target.closest("[data-lang]");

    if (langChoice) {
      e.preventDefault();
      const code = langChoice.getAttribute("data-lang");
      if (code) {
        window.location.href = getBlogMeta().base + "/" + code + "/blog/";
      }
      return;
    }

    if (langBtn && langDrop) {
      e.preventDefault();
      e.stopPropagation();
      langDrop.classList.toggle("hidden");
      if (mobMenu) mobMenu.classList.add("hidden");
      return;
    }

    if (mobBtn && mobMenu) {
      e.preventDefault();
      e.stopPropagation();
      const isHidden = mobMenu.classList.toggle("hidden");
      mobBtn.setAttribute("aria-expanded", String(!isHidden));
      if (langDrop) langDrop.classList.add("hidden");
      return;
    }

    if (langDrop && !langDrop.contains(e.target)) {
      langDrop.classList.add("hidden");
    }
  });
})();
