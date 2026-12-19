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
    en: { home: "Home", cities: "Cities & Destinations", cats: "Categories", history: "History of Morocco", blog: "Blog", contact: "Contact", guides: "City Guides" },
    fr: { home: "Accueil", cities: "Villes & Destinations", cats: "Catégories", history: "Histoire du Maroc", blog: "Blog", contact: "Contact", guides: "Guides villes" },
    es: { home: "Inicio", cities: "Ciudades y Destinos", cats: "Categorías", history: "Historia de Marruecos", blog: "Blog", contact: "Contacto", guides: "Guías de ciudades" },
    ar: { home: "الرئيسية", cities: "المدن والوجهات", cats: "التصنيفات", history: "تاريخ المغرب", blog: "المدونة", contact: "اتصل بنا", guides: "أدلة المدن" }
  };

  var cur = LANGS.find(function (x) { return x.code === lang; }) || LANGS[0];
  var t = LABELS[lang] || LABELS.en;

  function replaceLabelInElement(el, newText) {
    // Si un enfant direct contient le libellé (ex. <span>Home</span>), on ne remplace que lui pour garder flèches/icônes
    var kids = Array.prototype.slice.call(el.children || []);
    for (var i = 0; i < kids.length; i++) {
      var k = kids[i];
      var kt = (k.textContent || "").trim();
      if (/^(Home|Accueil|Inicio|الرئيسية|Cities\s*&\s*Destinations|Villes\s*&\s*Destinations|Ciudades\s*y\s*Destinos|المدن\s*والوجهات|Categories|Catégories|Categorías|التصنيفات|History\s*of\s*Morocco|Histoire\s*du\s*Maroc|Historia\s*de\s*Marruecos|تاريخ\s*المغرب|Blog|المدونة|Contact|Contacto|اتصل\s*بنا)$/i.test(kt)) {
        k.textContent = newText;
        return;
      }
    }
    // Sinon remplacer le premier nœud texte non vide
    for (var j = 0; j < el.childNodes.length; j++) {
      var n = el.childNodes[j];
      if (n.nodeType === 3 && n.nodeValue.trim()) {
        n.nodeValue = " " + newText + " ";
        return;
      }
    }
    el.textContent = newText;
  }

  function syncLangMenu() {
    var btn = document.getElementById("lang-menu-button");
    if (btn) {
      var badgeEl = btn.querySelector("[data-lang-badge], span");
      if (badgeEl) badgeEl.textContent = cur.badge;
      var flagEl = btn.querySelector("[data-lang-flag]");
      if (flagEl) flagEl.textContent = cur.flag;
      else if (btn.firstChild && btn.firstChild.nodeType === 3 && btn.firstChild.nodeValue.trim().length <= 4) {
        btn.firstChild.nodeValue = cur.flag + " ";
      }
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
      if (/^(Home|Accueil|Inicio|الرئيسية)$/i.test(txt)) replaceLabelInElement(el, t.home);
      else if (/^(Cities\s*&\s*Destinations|Villes\s*&\s*Destinations|Ciudades\s*y\s*Destinos|المدن\s*والوجهات)$/i.test(txt)) replaceLabelInElement(el, t.cities);
      else if (/^(Categories|Catégories|Categorías|التصنيفات)$/i.test(txt)) replaceLabelInElement(el, t.cats);
      else if (/^(History\s*of\s*Morocco|Histoire\s*du\s*Maroc|Historia\s*de\s*Marruecos|تاريخ\s*المغرب)$/i.test(txt)) replaceLabelInElement(el, t.history);
      else if (/^(Blog|المدونة)$/i.test(txt)) replaceLabelInElement(el, t.blog);
      else if (/^(Contact|Contacto|اتصل\s*بنا)$/i.test(txt)) replaceLabelInElement(el, t.contact);
      else if (/^City\s*Guides$/i.test(txt)) replaceLabelInElement(el, t.guides);
    });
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
  setTimeout(syncAll, 200);
  setTimeout(syncAll, 700);
})();
