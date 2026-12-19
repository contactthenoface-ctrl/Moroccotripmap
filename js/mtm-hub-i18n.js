(function () {
  var m = location.pathname.match(/\/(en|fr|es|ar)\/blog(\/|$)/);
  if (!m) return;
  var lang = m[1];

  try {
    localStorage.setItem("preferred_lang", lang);
    localStorage.setItem("mtm_lang", lang);
  } catch (e) {}

  document.documentElement.setAttribute("lang", lang);
  document.documentElement.setAttribute("dir", lang === "ar" ? "rtl" : "ltr");

  var LABELS = {
    en: { badge: "EN", home: "Home", cities: "Cities & Destinations", cats: "Categories", history: "History of Morocco", blog: "Blog", contact: "Contact" },
    fr: { badge: "FR", home: "Accueil", cities: "Villes & Destinations", cats: "Catégories", history: "Histoire du Maroc", blog: "Blog", contact: "Contact" },
    es: { badge: "ES", home: "Inicio", cities: "Ciudades y Destinos", cats: "Categorías", history: "Historia de Marruecos", blog: "Blog", contact: "Contacto" },
    ar: { badge: "AR", home: "الرئيسية", cities: "المدن والوجهات", cats: "التصنيفات", history: "تاريخ المغرب", blog: "المدونة", contact: "اتصل بنا" }
  };
  var t = LABELS[lang] || LABELS.en;

  function setNodeText(el, val) {
    var textNodes = [];
    for (var i = 0; i < el.childNodes.length; i++) {
      if (el.childNodes[i].nodeType === 3 && el.childNodes[i].nodeValue.trim()) {
        textNodes.push(el.childNodes[i]);
      }
    }
    if (textNodes.length === 1) {
      textNodes[0].nodeValue = " " + val + " ";
    } else if (!el.querySelector("svg,img")) {
      el.textContent = val;
    }
  }

  function sync() {
    var btn = document.getElementById("lang-menu-button");
    if (btn) {
      var sp = btn.querySelector("span[data-lang-badge], span");
      if (sp) {
        sp.textContent = t.badge;
      } else {
        setNodeText(btn, t.badge);
      }
    }

    var dr = document.getElementById("mobile-menu");
    if (dr) {
      dr.setAttribute("dir", lang === "ar" ? "rtl" : "ltr");
      dr.classList.remove("bg-creme/95", "backdrop-blur-md", "bg-white/80", "bg-white/90", "backdrop-blur");
      dr.style.setProperty("background-color", "#f6f3ec", "important");
      dr.style.setProperty("backdrop-filter", "none", "important");

      dr.querySelectorAll("a, button").forEach(function (el) {
        var txt = (el.textContent || "").trim();
        if (/^Home$/i.test(txt)) setNodeText(el, t.home);
        else if (/Cities\s*&\s*Destinations/i.test(txt)) setNodeText(el, t.cities);
        else if (/^Categories$/i.test(txt)) setNodeText(el, t.cats);
        else if (/History of Morocco/i.test(txt)) setNodeText(el, t.history);
        else if (/^Blog$/i.test(txt)) setNodeText(el, t.blog);
        else if (/^Contact$/i.test(txt)) setNodeText(el, t.contact);
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", sync);
  } else {
    sync();
  }
  setTimeout(sync, 250);
  setTimeout(sync, 800);
})();
