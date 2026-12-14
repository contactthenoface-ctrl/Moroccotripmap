(function () {
  var AVAILABLE_ROOT_SLUGS = ["agadir", "al-hoceima", "asilah", "azilal", "azrou", "beni-mellal", "boujdour", "casablanca", "chefchaouen", "contact", "dakhla", "destinations", "el-jadida", "erfoud", "errachidia", "essaouira", "fes", "figuig", "guelmim", "ifrane", "imilchil", "kenitra", "laayoune", "larache", "marrakech", "meknes", "merzouga", "midelt", "nador", "oualidia", "ouarzazate", "oujda", "rabat", "safi", "sale", "sefrou", "sidi-ifni", "smara", "tanger", "taroudant", "tetouan", "tinghir", "tiznit", "zagora"];
  var AVAILABLE_MK_PLACES = ["el-bacha-museum.html", "jardin-majorelle.html", "jardin-menara.html", "jemaa-el-fnaa.html", "koutoubia.html", "medersa-ben-youssef.html", "palais-bahia.html", "palais-el-badi.html", "tombeaux-saadiens.html"];
  var GASTRO_HREF = null;
  var RIADS_HREF = null;
  var TRANSPORT_HREF = null;

  var CITY_ALIASES = {
    "marrakech": ["Marrakech", "مراكش"],
    "fes": ["Fès", "Fes", "Fez", "فاس"],
    "casablanca": ["Casablanca", "الدار البيضاء"],
    "rabat": ["Rabat", "الرباط"],
    "tangier": ["Tangier", "Tanger", "طنجة"],
    "tanger": ["Tanger", "Tangier", "طنجة"],
    "chefchaouen": ["Chefchaouen", "شفشاون"],
    "essaouira": ["Essaouira", "Esauira", "الصويرة"],
    "agadir": ["Agadir", "أكادير"],
    "ouarzazate": ["Ouarzazate", "ورززات"],
    "merzouga": ["Merzouga", "مرزوقة"],
    "safi": ["Safi", "آسفي"],
    "sale": ["Salé", "Sale", "سلا"],
    "sefrou": ["Sefrou", "صفرو"],
    "sidi-ifni": ["Sidi Ifni", "سيدي إفني"],
    "smara": ["Smara", "السمارة"],
    "taroudant": ["Taroudant", "تارودانت"],
    "tetouan": ["Tétouan", "Tetouan", "تطوان"],
    "tinghir": ["Tinghir", "تنغير"],
    "tiznit": ["Tiznit", "تيزنيت"],
    "zagora": ["Zagora", "زاكورة"]
  };

  var PLACE_ALIASES = {
    "medersa-ben-youssef.html": ["Ben Youssef Madrasa", "Medersa Ben Youssef", "Madraza Ben Youssef", "مدرسة ابن يوسف"],
    "jemaa-el-fnaa.html": ["Jemaa el-Fnaa", "Jemaa el-Fna", "ساحة جامع الفنا", "جامع الفنا"],
    "jardin-majorelle.html": ["Jardin Majorelle", "Majorelle Garden", "حديقة ماجوريل"],
    "jardin-menara.html": ["Menara Gardens", "Menara Garden", "Jardins de la Ménara", "Jardines de la Menara", "حدائق المنارة", "المنارة"],
    "koutoubia.html": ["Koutoubia", "الكتبية"],
    "palais-bahia.html": ["Bahia Palace", "Palais de la Bahia", "Palacio de la Bahía", "قصر الباهية"],
    "palais-el-badi.html": ["El Badi Palace", "Palais El Badi", "Palacio El Badi", "قصر البديع"],
    "tombeaux-saadiens.html": ["Saadian Tombs", "Tombeaux Saadiens", "Tumbas Saadíes", "القبور السعدية"],
    "el-bacha-museum.html": ["El Bacha Museum", "Dar El Bacha", "Musée Dar El Bacha", "متحف الباشا"]
  };

  var MAX_LINKS_PER_BLOCK = 2;
  var SKIP_PARENTS = "a, h1, h2, h3, h4, h5, h6, button, script, style, noscript, svg, summary, header, nav, footer";

  function escapeRx(str) {
    return String(str).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  function buildEntries() {
    var list = [];

    AVAILABLE_MK_PLACES.forEach(function (fname) {
      var terms = PLACE_ALIASES[fname];
      if (!terms || !terms.length) return;
      list.push({
        href: "../places/marrakech-places/" + fname,
        terms: terms
      });
    });

    AVAILABLE_ROOT_SLUGS.forEach(function (slug) {
      var terms = CITY_ALIASES[slug];
      if (!terms || !terms.length) return;
      list.push({
        href: "../" + slug + ".html",
        terms: terms
      });
    });

    if (GASTRO_HREF) {
      list.push({ href: GASTRO_HREF, terms: ["gastronomy", "gastronomie", "street food", "المطبخ المغربي"] });
    }
    if (RIADS_HREF) {
      list.push({ href: RIADS_HREF, terms: ["riads", "riad", "hébergements", "الرياضات"] });
    }
    if (TRANSPORT_HREF) {
      list.push({ href: TRANSPORT_HREF, terms: ["taxis", "taxi", "transfers", "transport", "النقل"] });
    }

    // Trier du terme le plus long au plus court pour éviter les correspondances partielles
    list.sort(function (a, b) {
      var la = Math.max.apply(null, a.terms.map(function (t) { return t.length; }));
      var lb = Math.max.apply(null, b.terms.map(function (t) { return t.length; }));
      return lb - la;
    });

    return list;
  }

  
  function isForbiddenZone(el) {
    if (!el) return true;
    if (el.closest("header, nav, footer, #more-marrakech-articles, [data-city-related]")) return true;
    if (el.closest(".bg-vert, [class*='bg-vert'], [class*='from-vert'], #article-hero-img")) return true;
    if (el.closest("[data-i18n*='.hero.']")) return true;

    // Exclure le bloc hero en tête d'article (contient l'image hero ou h1)
    var heroContainer = el.closest("div.relative, section");
    if (heroContainer && (heroContainer.querySelector("#article-hero-img") || heroContainer.querySelector("h1"))) {
      return true;
    }

    // Exclure tout ancêtre dont le fond calculé est vert foncé
    var cur = el;
    while (cur && cur !== document.body && window.getComputedStyle) {
      var bg = window.getComputedStyle(cur).backgroundColor || "";
      var m = bg.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
      if (m) {
        var r = parseInt(m[1], 10), g = parseInt(m[2], 10), b = parseInt(m[3], 10);
        if (g > r + 25 && g > b + 15 && r < 90) {
          return true;
        }
      }
      cur = cur.parentElement;
    }
    return false;
  }

  function linkifyBlock(block, entries, currentPage) {
    if (!block || block.closest(SKIP_PARENTS) || isForbiddenZone(block)) return;
    if (block.closest("#more-marrakech-articles, [data-city-related]")) return;

    // Compter les liens déjà présents dans ce bloc
    var existingLinks = block.querySelectorAll("a");
    if (existingLinks.length >= MAX_LINKS_PER_BLOCK) return;

    var added = 0;
    var usedHrefs = {};
    for (var i = 0; i < existingLinks.length; i++) {
      usedHrefs[existingLinks[i].getAttribute("href") || ""] = true;
    }

    var walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT, null, false);
    var textNodes = [];
    var n;
    while ((n = walker.nextNode())) {
      if (!n.nodeValue || !n.nodeValue.trim()) continue;
      if (n.parentElement && n.parentElement.closest(SKIP_PARENTS)) continue;
      textNodes.push(n);
    }

    for (var tIdx = 0; tIdx < textNodes.length; tIdx++) {
      if (existingLinks.length + added >= MAX_LINKS_PER_BLOCK) break;
      var tNode = textNodes[tIdx];
      var txt = tNode.nodeValue;

      for (var eIdx = 0; eIdx < entries.length; eIdx++) {
        if (existingLinks.length + added >= MAX_LINKS_PER_BLOCK) break;
        var entry = entries[eIdx];
        if (usedHrefs[entry.href]) continue;
        if (currentPage && entry.href.indexOf("/" + currentPage) !== -1) continue;

        for (var kIdx = 0; kIdx < entry.terms.length; kIdx++) {
          var term = entry.terms[kIdx];
          var isArabic = /[\u0600-\u06FF]/.test(term);
          var rxStr = isArabic ? escapeRx(term) : "(?<![A-Za-zÀ-ÿ])" + escapeRx(term) + "(?![A-Za-zÀ-ÿ])";
          var rx = new RegExp(rxStr, "i");
          var m = rx.exec(txt);
          if (m) {
            var before = txt.slice(0, m.index);
            var matchStr = m[0];
            var after = txt.slice(m.index + matchStr.length);

            var frag = document.createDocumentFragment();
            if (before) frag.appendChild(document.createTextNode(before));

            var a = document.createElement("a");
            a.href = entry.href;
            a.className = "text-vert font-medium underline decoration-sable/50 hover:text-sable transition";
            a.textContent = matchStr;
            frag.appendChild(a);

            if (after) frag.appendChild(document.createTextNode(after));
            tNode.parentNode.replaceChild(frag, tNode);

            usedHrefs[entry.href] = true;
            added++;
            break;
          }
        }
      }
    }
  }

  function applyMaillage() {
    var entries = buildEntries();
    if (!entries.length) return;
    var pathParts = (location.pathname || "").split("/").filter(Boolean);
    var curPage = pathParts[pathParts.length - 1] || "";

    var mainArea = document.querySelector("main") || document.body;
    if (!mainArea) return;

    var blocks = mainArea.querySelectorAll("p, li");
    for (var i = 0; i < blocks.length; i++) {
      var b = blocks[i];
      var plain = (b.textContent || "").trim();
      if (plain.length < 30) continue;
      linkifyBlock(b, entries, curPage);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      applyMaillage();
      setTimeout(applyMaillage, 400);
    });
  } else {
    applyMaillage();
    setTimeout(applyMaillage, 400);
  }

  window.addEventListener("load", function () {
    setTimeout(applyMaillage, 300);
  });

  if (window.MutationObserver) {
    var obsTimer = null;
    var obs = new MutationObserver(function () {
      clearTimeout(obsTimer);
      obsTimer = setTimeout(applyMaillage, 180);
    });
    obs.observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ["lang", "dir"] });
  }
})();
