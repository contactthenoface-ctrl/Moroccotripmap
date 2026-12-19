(function () {
  var m = location.pathname.match(/\/(en|fr|es|ar)\/blog(\/|$)/);
  if (!m) return;
  var lang = m[1];
  var base = "/Moroccotripmap";

  try {
    localStorage.setItem("preferred_lang", lang);
    localStorage.setItem("mtm_lang", lang);
  } catch (e) {}

  document.documentElement.setAttribute("lang", lang);
  document.documentElement.setAttribute("dir", lang === "ar" ? "rtl" : "ltr");

  var LANGS = [
    { code: "en", badge: "EN", label: "English", flag: "🇬🇧", href: base + "/en/blog/" },
    { code: "fr", badge: "FR", label: "Français", flag: "🇫🇷", href: base + "/fr/blog/" },
    { code: "es", badge: "ES", label: "Español", flag: "🇪🇸", href: base + "/es/blog/" },
    { code: "ar", badge: "AR", label: "العربية", flag: "🇲🇦", href: base + "/ar/blog/" }
  ];

  var LABELS = {
    en: {
      home: "Home", cities: "Cities & Destinations", cats: "Categories",
      history: "History of Morocco", blog: "Blog", contact: "Contact", guides: "City Guides",
      subs: {
        stays: "Stays & Riads",
        gastronomy: "Gastronomy",
        experiences: "Experiences",
        monuments: "Monuments & Museums",
        transport: "Transport & Rental",
        itineraries: "Itineraries",
        guides: "Travel Guides"
      }
    },
    fr: {
      home: "Accueil", cities: "Villes & Destinations", cats: "Catégories",
      history: "Histoire du Maroc", blog: "Blog", contact: "Contact", guides: "Guides villes",
      subs: {
        stays: "Riads & Hébergements",
        gastronomy: "Gastronomie",
        experiences: "Expériences",
        monuments: "Monuments & Musées",
        transport: "Transport & Location",
        itineraries: "Itinéraires",
        guides: "Guides de voyage"
      }
    },
    es: {
      home: "Inicio", cities: "Ciudades y Destinos", cats: "Categorías",
      history: "Historia de Marruecos", blog: "Blog", contact: "Contacto", guides: "Guías de ciudades",
      subs: {
        stays: "Riads y Alojamientos",
        gastronomy: "Gastronomía",
        experiences: "Experiencias",
        monuments: "Monumentos y Museos",
        transport: "Transporte y Alquiler",
        itineraries: "Itinerarios",
        guides: "Guías de viaje"
      }
    },
    ar: {
      home: "الرئيسية", cities: "المدن والوجهات", cats: "الفئات",
      history: "تاريخ المغرب", blog: "المدونة", contact: "اتصل بنا", guides: "أدلة المدن",
      subs: {
        stays: "الإقامة والرياض",
        gastronomy: "المطبخ المغربي",
        experiences: "تجارب سياحية",
        monuments: "المآثر والمتاحف",
        transport: "النقل والكراء",
        itineraries: "مسارات الرحلات",
        guides: "أدلة السفر"
      }
    }
  };

  var cur = LANGS.find(function (x) { return x.code === lang; }) || LANGS[0];
  var t = LABELS[lang] || LABELS.en;

  function setTextPreserveIcons(el, val) {
    var kids = Array.prototype.slice.call(el.children || []);
    for (var i = 0; i < kids.length; i++) {
      var k = kids[i];
      if (!k.querySelector("svg,img") && (k.textContent || "").trim()) {
        k.textContent = val;
        return;
      }
    }
    for (var j = 0; j < el.childNodes.length; j++) {
      var n = el.childNodes[j];
      if (n.nodeType === 3 && n.nodeValue.trim()) {
        n.nodeValue = " " + val + " ";
        return;
      }
    }
    el.textContent = val;
  }

  function cleanFlagNodes(btn) {
    // Supprime les emojis drapeaux en double (ex. 🇬🇧 à côté de 🇲🇦)
    var flagRe = /[\uD83C][\uDDE6-\uDDFF]{2}/g;
    for (var i = btn.childNodes.length - 1; i >= 0; i--) {
      var n = btn.childNodes[i];
      if (n.nodeType === 3 && flagRe.test(n.nodeValue)) {
        btn.removeChild(n);
      }
    }
    btn.querySelectorAll("span").forEach(function (sp) {
      if (sp.dataset.langBadge === "1") return;
      var txt = (sp.textContent || "").trim();
      if (txt && flagRe.test(txt) && txt.replace(flagRe, "").trim() === "") {
        sp.remove();
      }
    });
  }

  function syncLangMenu() {
    var btn = document.getElementById("lang-menu-button");
    if (btn) {
      cleanFlagNodes(btn);
      var badge = btn.querySelector('[data-lang-badge="1"]') || btn.querySelector("span");
      if (!badge) {
        badge = document.createElement("span");
        badge.dataset.langBadge = "1";
        btn.appendChild(badge);
      }
      badge.dataset.langBadge = "1";
      badge.textContent = cur.badge;

      var flagSpan = document.createElement("span");
      flagSpan.textContent = cur.flag;
      btn.insertBefore(flagSpan, badge);
    }

    var dd = document.getElementById("lang-menu-dropdown");
    if (dd) {
      dd.innerHTML = LANGS.map(function (item) {
        var active = item.code === lang ? " font-bold bg-[#f6f3ec]" : "";
        return (
          '<a href="' + item.href + '" data-lang="' + item.code + '" ' +
          'class="flex items-center gap-2 px-4 py-2.5 text-sm text-sombre hover:bg-[#f6f3ec] transition' + active + '">' +
          '<span>' + item.flag + '</span>' +
          '<span>' + item.label + '</span>' +
          '</a>'
        );
      }).join("");
    }
  }

  function translateSubs(root) {
    var map = [
      [/^Stays\s*&\s*Riads$/i, t.subs.stays],
      [/^Gastronomy$/i, t.subs.gastronomy],
      [/^Experiences$/i, t.subs.experiences],
      [/^Monuments\s*&\s*Museums$/i, t.subs.monuments],
      [/^Transport\s*&\s*Rental$/i, t.subs.transport],
      [/^Itineraries$/i, t.subs.itineraries],
      [/^Travel\s*Guides$/i, t.subs.guides]
    ];
    root.querySelectorAll("a, button, span").forEach(function (el) {
      if (el.closest("#lang-menu-dropdown")) return;
      var txt = (el.textContent || "").trim();
      for (var i = 0; i < map.length; i++) {
        if (map[i][0].test(txt)) {
          setTextPreserveIcons(el, map[i][1]);
          break;
        }
      }
    });
  }

  function syncDrawer() {
    var dr = document.getElementById("mobile-menu");
    if (!dr) return;

    dr.setAttribute("dir", lang === "ar" ? "rtl" : "ltr");
    dr.classList.remove("bg-creme/95", "backdrop-blur-md", "bg-white/80", "bg-white/90", "backdrop-blur");
    dr.style.setProperty("background-color", "#f6f3ec", "important");
    dr.style.setProperty("backdrop-filter", "none", "important");

    dr.querySelectorAll("a, button, span").forEach(function (el) {
      if (el.closest("#lang-menu-dropdown")) return;
      var txt = (el.textContent || "").trim();
      if (/^(Home|Accueil|Inicio|الرئيسية)$/i.test(txt)) setTextPreserveIcons(el, t.home);
      else if (/^(Cities\s*&\s*Destinations|Villes\s*&\s*Destinations|Ciudades\s*y\s*Destinos|المدن\s*والوجهات)$/i.test(txt)) setTextPreserveIcons(el, t.cities);
      else if (/^(Categories|Catégories|Categorías|التصنيفات|الفئات)$/i.test(txt)) setTextPreserveIcons(el, t.cats);
      else if (/^(History\s*of\s*Morocco|Histoire\s*du\s*Maroc|Historia\s*de\s*Marruecos|تاريخ\s*المغرب)$/i.test(txt)) setTextPreserveIcons(el, t.history);
      else if (/^(Blog|المدونة)$/i.test(txt)) setTextPreserveIcons(el, t.blog);
      else if (/^(Contact|Contacto|اتصل\s*بنا)$/i.test(txt)) setTextPreserveIcons(el, t.contact);
      else if (/^(City\s*Guides|أدلة\s*المدن)$/i.test(txt)) setTextPreserveIcons(el, t.guides);
    });

    translateSubs(dr);
  }

  function syncAll() {
    syncLangMenu();
    syncDrawer();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", syncAll);
  } else {
    syncAll();
  }
  setTimeout(syncAll, 250);
  setTimeout(syncAll, 800);
})();
