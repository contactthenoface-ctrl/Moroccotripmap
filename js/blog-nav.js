(function () {
  if (window.__mtmBlogNavReady) return;
  window.__mtmBlogNavReady = true;

  const LABELS = { fr: "FR", en: "EN", es: "ES", ar: "AR" };

  const FLAGS = {
    en: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30" width="20" height="15" class="rounded-sm shadow-sm"><clipPath id="s"><path d="M0,0 v30 h60 v-30 z"/></clipPath><clipPath id="t"><path d="M30,15 h30 v15 z v-15 h-30 z h-30 v15 z v15 h30 z"/></clipPath><g clip-path="url(#s)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#t)" stroke="#C8102E" stroke-width="4"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>',
    fr: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3 2" width="20" height="15" class="rounded-sm shadow-sm"><rect width="3" height="2" fill="#ED2939"/><rect width="2" height="2" fill="#fff"/><rect width="1" height="2" fill="#002395"/></svg>',
    es: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 500" width="20" height="15" class="rounded-sm shadow-sm"><rect width="750" height="500" fill="#c60b1e"/><rect y="125" width="750" height="250" fill="#ffc400"/></svg>',
    ar: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600" width="20" height="15" class="rounded-sm shadow-sm"><rect width="900" height="600" fill="#c1272d"/><polygon fill="none" stroke="#006233" stroke-width="15" points="450,170 361,441 593,273 307,273 639,441"/></svg>'
  };

  const I18N = {
    fr: {
      "mobile_menu.language_title": "Langue / Language",
      "nav.home": "Accueil",
      "nav.cities": "Villes & Destinations",
      "nav.categories": "Catégories",
      "nav.cat_stays": "Riads & Séjours",
      "nav.cat_gastronomy": "Gastronomie",
      "nav.cat_experiences": "Expériences",
      "nav.cat_museums": "Monuments & Musées",
      "nav.cat_transport": "Transport & Location",
      "nav.cat_itineraries": "Itinéraires",
      "nav.cat_guides": "Guides de voyage",
      "nav.history": "Histoire du Maroc",
      "nav.blog": "Blog",
      "nav.contact": "Contact",
      "nav.interactive_map": "Carte interactive",
      "footer.about_text": "Découvrir. Planifier. Vivre le Maroc. Le guide culturel et répertoire touristique de référence pour explorer le Maroc.",
      "footer.recommended_title": "Pages recommandées",
      "footer.link_marrakech": "Guide Marrakech",
      "footer.link_fes": "Guide Fès",
      "azilal_page.footer_link": "Guide Azilal",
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
      "mobile_menu.language_title": "Language / Langue",
      "nav.home": "Home",
      "nav.cities": "Cities & Destinations",
      "nav.categories": "Categories",
      "nav.cat_stays": "Stays & Riads",
      "nav.cat_gastronomy": "Gastronomy",
      "nav.cat_experiences": "Experiences",
      "nav.cat_museums": "Monuments & Museums",
      "nav.cat_transport": "Transport & Rental",
      "nav.cat_itineraries": "Itineraries",
      "nav.cat_guides": "Travel Guides",
      "nav.history": "History of Morocco",
      "nav.blog": "Blog",
      "nav.contact": "Contact",
      "nav.interactive_map": "Interactive Map",
      "footer.about_text": "Discover. Plan. Experience Morocco. The premier tourism directory and cultural travel guide for visitors exploring Morocco.",
      "footer.recommended_title": "Recommended Pages",
      "footer.link_marrakech": "Marrakech Travel Guide",
      "footer.link_fes": "Fes Travel Guide",
      "azilal_page.footer_link": "Azilal Travel Guide",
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
      "footer.link_itineraries": "Circuits & Itinéraires",
      "footer.connect_title": "Connect",
      "footer.youtube_text": "Follow our YouTube channel for video travel guides:",
      "footer.copyright": "© MoroccoTripMap. All rights reserved."
    },
    es: {
      "mobile_menu.language_title": "Idioma / Langue",
      "nav.home": "Inicio",
      "nav.cities": "Ciudades y destinos",
      "nav.categories": "Categorías",
      "nav.cat_stays": "Riads y alojamientos",
      "nav.cat_gastronomy": "Gastronomía",
      "nav.cat_experiences": "Experiencias",
      "nav.cat_museums": "Monumentos y museos",
      "nav.cat_transport": "Transporte y alquiler",
      "nav.cat_itineraries": "Itinerarios",
      "nav.cat_guides": "Guías de viaje",
      "nav.history": "Historia de Marruecos",
      "nav.blog": "Blog",
      "nav.contact": "Contacto",
      "nav.interactive_map": "Mapa interactivo",
      "footer.about_text": "Descubre. Planifica. Vive Marruecos. La guía cultural y directorio turístico de referencia para viajar por Marruecos.",
      "footer.recommended_title": "Páginas recomendadas",
      "footer.link_marrakech": "Guía de Marrakech",
      "footer.link_fes": "Guía de Fez",
      "azilal_page.footer_link": "Guía de Azilal",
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
      "mobile_menu.language_title": "اللغة / Language",
      "nav.home": "الرئيسية",
      "nav.cities": "المدن والوجهات",
      "nav.categories": "التصنيفات",
      "nav.cat_stays": "رياضات وإقامات",
      "nav.cat_gastronomy": "المطبخ المغربي",
      "nav.cat_experiences": "تجارب",
      "nav.cat_museums": "معالم ومتاحف",
      "nav.cat_transport": "النقل والكراء",
      "nav.cat_itineraries": "مسارات",
      "nav.cat_guides": "أدلة السفر",
      "nav.history": "تاريخ المغرب",
      "nav.blog": "المدونة",
      "nav.contact": "اتصل بنا",
      "nav.interactive_map": "الخريطة التفاعلية",
      "footer.about_text": "اكتشف. خطط. عش المغرب. الدليل السياحي والثقافي لاستكشاف المدن والتجارب المغربية.",
      "footer.recommended_title": "صفحات مقترحة",
      "footer.link_marrakech": "دليل مراكش",
      "footer.link_fes": "دليل فاس",
      "azilal_page.footer_link": "دليل أزيلال",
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
      lang: m ? m[1] : "en",
      base: location.pathname.includes("/Moroccotripmap") ? "/Moroccotripmap" : ""
    };
  }

  function syncLangUI(lang) {
    const labelEl = document.getElementById("current-lang-label");
    const flagEl = document.getElementById("current-flag");
    if (labelEl && LABELS[lang]) labelEl.textContent = LABELS[lang];
    if (flagEl && FLAGS[lang]) flagEl.innerHTML = FLAGS[lang];

    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

    try {
      localStorage.setItem("mtm_lang", lang);
      localStorage.setItem("lang", lang);
      localStorage.setItem("preferred_lang", lang);
      document.cookie = "mtm_lang=" + lang + ";path=/;max-age=2592000;SameSite=Lax";
    } catch (_) {}

    const base = getBlogMeta().base;
    document.querySelectorAll('a[data-i18n="nav.home"], a[href="/Moroccotripmap/"], a[href="/Moroccotripmap"]').forEach((a) => {
      // Si la page d'accueil localisée existe, on y pointe ; sinon on garde la racine avec langue mémorisée
      const homeLink = a.closest("a") || a;
      if (homeLink && homeLink.getAttribute("data-home-bound") !== "1") {
        homeLink.setAttribute("data-home-bound", "1");
        homeLink.addEventListener("click", () => {
          try {
            localStorage.setItem("mtm_lang", lang);
            localStorage.setItem("lang", lang);
      localStorage.setItem("preferred_lang", lang);
          } catch (_) {}
        });
      }
    });

    const base = getBlogMeta().base;
    document.querySelectorAll('a[data-i18n="nav.home"], a[href="/Moroccotripmap/"], a[href="/Moroccotripmap"]').forEach((a) => {
      if (a.getAttribute("data-home-href-bound") === "1") return;
      a.setAttribute("data-home-href-bound", "1");
      try {
        const u = new URL(a.href, location.origin);
        u.searchParams.set("lang", lang);
        a.href = u.pathname + u.search;
      } catch (_) {}
    });

    const dict = I18N[lang];
    if (!dict) return;

    document.querySelectorAll("header [data-i18n], #mobile-menu [data-i18n], footer [data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (!key || !dict[key]) return;
      el.textContent = dict[key];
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

  function applyWhenReady() {
    const lang = getBlogMeta().lang;
    syncLangUI(lang);
    setTimeout(() => syncLangUI(lang), 120);
  }

  document.addEventListener("DOMContentLoaded", applyWhenReady);
  applyWhenReady();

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
