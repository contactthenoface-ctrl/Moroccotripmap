(function () {
  if (window.__mtmBlockDupCityRelated) return;
  window.__mtmBlockDupCityRelated = true;

  function shouldSkipRelatedInjection() {
    if (document.getElementById("mtm-chef-related-guides")) return true;
    var btxt = (document.body && document.body.textContent) || "";
    if (btxt.indexOf("مقالات المدينة نفسها") !== -1) return true;
    if (window.location.pathname.indexOf("first-time-in-chefchaouen") !== -1) return true;
    return false;
  }

  function purgeDupNodes() {
    if (!shouldSkipRelatedInjection()) return;
    var keepSec = document.getElementById("mtm-chef-related-guides");
    document.querySelectorAll("section, aside, main > div, div").forEach(function (el) {
      if (!el || !el.parentNode || el.closest("header, nav, footer")) return;
      if (keepSec && (el === keepSec || keepSec.contains(el) || el.contains(keepSec))) return;
      var t = el.textContent || "";
      if ((t.indexOf("أدلة المدينة نفسها") !== -1 || t.indexOf("المزيد من المقالات والأدلة") !== -1) && t.indexOf("مقالات المدينة نفسها") === -1) {
        if (el.matches("section, aside") || t.indexOf("المزيد من المقالات والأدلة") !== -1 || t.indexOf("أدلة المدينة نفسها") === 0) {
          el.remove();
        }
      }
    });
  }

  var _origCreateEl = document.createElement.bind(document);
  document.createElement = function (tagName) {
    var node = _origCreateEl(tagName);
    if (shouldSkipRelatedInjection() && String(tagName).toLowerCase() === "section") {
      setTimeout(purgeDupNodes, 0);
    }
    return node;
  };

  document.addEventListener("DOMContentLoaded", function () {
    purgeDupNodes();
    setTimeout(purgeDupNodes, 100);
    setTimeout(purgeDupNodes, 400);
  });
  window.addEventListener("languageChanged", function () {
    setTimeout(purgeDupNodes, 30);
  });
})();

(function () {
  if (/chefchaouen/i.test(window.location.pathname) || /chefchaouen/i.test(document.title || "")) {
    window.__MTM_SKIP_RELATED_MARRAKECH = true;
  }
})();

(function () {
  var CITY_LABELS = {
    marrakech: { fr: "Marrakech", en: "Marrakech", es: "Marrakech", ar: "مراكش" },
    fes: { fr: "Fès", en: "Fes", es: "Fez", ar: "فاس" },
    casablanca: { fr: "Casablanca", en: "Casablanca", es: "Casablanca", ar: "الدار البيضاء" },
    tangier: { fr: "Tanger", en: "Tangier", es: "Tánger", ar: "طنجة" },
    chefchaouen: { fr: "Chefchaouen", en: "Chefchaouen", es: "Chefchaouen", ar: "شفشاون" }
  };

  var SECTION_COPY = {
    fr: {
      badge: "Articles de la même ville",
      titlePrefix: "Autres articles & guides — ",
      subtitle: "Retrouvez les autres guides rédigés pour cette destination avec leurs visuels dédiés."
    },
    en: {
      badge: "Same City Guides",
      titlePrefix: "More articles & guides — ",
      subtitle: "Browse other guides written for this city with topic-matched imagery."
    },
    es: {
      badge: "Guías de la misma ciudad",
      titlePrefix: "Más artículos y guías — ",
      subtitle: "Consulta otras guías redactadas para este destino con sus imágenes."
    },
    ar: {
      badge: "مقالات المدينة نفسها",
      titlePrefix: "مقالات وأدلة أخرى — ",
      subtitle: "تصفح الأدلة الأخرى المخصصة لهذه المدينة مع صورها."
    }
  };

  var FALLBACK_MARRAKECH = [
    {
      slug: "marrakech-food-guide.html",
      url: "marrakech-food-guide.html",
      city: "marrakech",
      hero_images: ["/Moroccotripmap/images/gastronomy/tanjia-marrakchia-maroc.webp"],
      topic_hero: "/Moroccotripmap/images/gastronomy/tanjia-marrakchia-maroc.webp",
      title: {
        fr: "Guide Gastronomique de Marrakech : Tanjia, Méchoui, Riads & Street Food",
        en: "Marrakech Food Guide: Tanjia, Mechoui, Riads, Street Food & Dining Tips",
        es: "Guía Gastronómica de Marrakech: Tanjia, Mechoui, Riads y Callejero",
        ar: "دليل طعام مراكش: الطنجية، المشوي، الرياض وأكل الشارع"
      }
    },
    {
      slug: "marrakech-gardens-guide.html",
      url: "marrakech-gardens-guide.html",
      city: "marrakech",
      hero_images: ["/Moroccotripmap/images/marrakech/place-jardin-majorelle.webp"],
      topic_hero: "/Moroccotripmap/images/marrakech/place-jardin-majorelle.webp",
      title: {
        fr: "Guide des Jardins de Marrakech : Majorelle, Jardin Secret, ANIMA & Parcs",
        en: "Marrakech Gardens Guide: Jardin Majorelle, Le Jardin Secret, ANIMA & Royal Parks",
        es: "Guía de Jardines de Marrakech: Majorelle, Jardin Secret, ANIMA y Parques",
        ar: "دليل حدائق مراكش: ماجوريل، الحديقة السرية، أنيما والمنتزهات"
      }
    },
    {
      slug: "marrakech-in-3-days.html",
      url: "marrakech-in-3-days.html",
      city: "marrakech",
      hero_images: ["/Moroccotripmap/images/marrakech/marrakech-3-days-day1.webp"],
      topic_hero: "/Moroccotripmap/images/marrakech/marrakech-3-days-day1.webp",
      title: {
        fr: "Marrakech en 3 Jours : Médina, Souks, Jardin Majorelle & Budget",
        en: "Marrakech in 3 Days: Medina, Souks, Jardin Majorelle & Dining Budget",
        es: "Marrakech en 3 Días: Medina, Zocos, Jardin Majorelle y Presupuesto",
        ar: "مراكش في 3 أيام: المدينة العتيقة، الأسواق، حديقة ماجوريل والميزانية"
      }
    }
  ];

  function getLang() {
    var l = (document.documentElement.getAttribute("lang") || "fr").toLowerCase();
    if (l.indexOf("ar") === 0) return "ar";
    if (l.indexOf("en") === 0) return "en";
    if (l.indexOf("es") === 0) return "es";
    return "fr";
  }

  function currentSlug() {
    var parts = window.location.pathname.split("/").filter(Boolean);
    return parts.length ? parts[parts.length - 1] : "";
  }

  function detectCity(articles) {
    var host = document.getElementById("more-marrakech-articles") || document.querySelector("[data-city-related]");
    if (host && host.getAttribute("data-city")) {
      return host.getAttribute("data-city").toLowerCase();
    }
    var slug = currentSlug();
    if (Array.isArray(articles)) {
      var found = articles.find(function (a) {
        return a && (a.slug === slug || (a.url && a.url.split("/").pop() === slug));
      });
      if (found && found.city) return String(found.city).toLowerCase();
    }
    if (slug.indexOf("marrakech") !== -1) return "marrakech";
    return "marrakech";
  }

  function resolveImage(art, city) {
    var raw =
      (Array.isArray(art.hero_images) && art.hero_images[0]) ||
      art.topic_hero ||
      art.city_hero ||
      ("/Moroccotripmap/images/home/city-" + city + ".webp");

    var inBlogDir = window.location.pathname.indexOf("/blog/") !== -1;
    if (inBlogDir && raw.indexOf("images/") === 0) {
      return "../" + raw;
    }
    return raw;
  }

  function resolveHref(art) {
    var href = art.url || art.slug || "#";
    var inBlogDir = window.location.pathname.indexOf("/blog/") !== -1;
    if (!inBlogDir && href.indexOf("blog/") !== 0 && href.indexOf("http") !== 0 && href.indexOf("../") !== 0) {
      return "blog/" + href;
    }
    return href;
  }

  function ensureSectionContainer() {
    var sec = document.getElementById("more-marrakech-articles") || document.querySelector("[data-city-related]");
    if (sec) return sec;

    var footer = document.querySelector("footer");
    if (!footer || !footer.parentElement) return null;

    sec = document.createElement("section");
    sec.id = "more-marrakech-articles";
    sec.setAttribute("data-city-related", "1");
    sec.className = "max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pb-12";
    sec.innerHTML =
      '<div class="bg-white rounded-3xl p-6 sm:p-8 border border-sable/20 shadow-sm space-y-6">' +
      '<div>' +
      '<span data-mtm-rel-badge class="text-xs font-bold text-sable uppercase tracking-wider"></span>' +
      '<h2 data-mtm-rel-title class="text-2xl sm:text-3xl font-bold text-vert mt-1"></h2>' +
      '<p data-mtm-rel-sub class="text-sm text-sombre/75 mt-1"></p>' +
      '</div>' +
      '<div id="marrakech-related-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"></div>' +
      '</div>';

    footer.parentElement.insertBefore(sec, footer);
    return sec;
  }

  function render(articles) {
    var sec = ensureSectionContainer();
    if (!sec) return;
    var grid = sec.querySelector("#marrakech-related-grid") || sec.querySelector("[data-city-related-grid]");
    if (!grid) return;

    var lang = getLang();
    var city = detectCity(articles);
    var slug = currentSlug();
    var copy = SECTION_COPY[lang] || SECTION_COPY.fr;
    var cityObj = CITY_LABELS[city] || { fr: city, en: city, es: city, ar: city };
    var cityName = cityObj[lang] || cityObj.en || city;

    var bEl = sec.querySelector("[data-mtm-rel-badge]") || sec.querySelector("#mtm-rel-badge");
    var tEl = sec.querySelector("[data-mtm-rel-title]") || sec.querySelector("#mtm-rel-title");
    var sEl = sec.querySelector("[data-mtm-rel-sub]") || sec.querySelector("#mtm-rel-sub");
    if (bEl) bEl.textContent = copy.badge;
    if (tEl) tEl.textContent = copy.titlePrefix + cityName;
    if (sEl) sEl.textContent = copy.subtitle;

    var pool = Array.isArray(articles) && articles.length ? articles : [];
    var cityArticles = pool.filter(function (a) {
      if (!a || String(a.city || "").toLowerCase() !== city) return false;
      var aSlug = (a.slug || a.url || "").split("/").pop();
      return aSlug && aSlug !== slug;
    });

    if (city === "marrakech") {
      FALLBACK_MARRAKECH.forEach(function (fb) {
        var fbSlug = (fb.slug || fb.url).split("/").pop();
        if (fbSlug === slug) return;
        var exists = cityArticles.some(function (a) {
          return ((a.slug || a.url || "").split("/").pop()) === fbSlug;
        });
        if (!exists) cityArticles.push(fb);
      });
    }

    if (!cityArticles.length) {
      sec.classList.add("hidden");
      return;
    }
    sec.classList.remove("hidden");

    grid.innerHTML = cityArticles.map(function (a) {
      var title = (a.title && (a.title[lang] || a.title.fr || a.title.en)) || a.slug;
      var cat = (a.category_label && (a.category_label[lang] || a.category_label.en)) || "";
      var img = resolveImage(a, city);
      var href = resolveHref(a);
      return (
        '<a href="' + href + '" class="group rounded-2xl overflow-hidden border border-sable/15 bg-creme/30 flex flex-col">' +
        '<div class="h-44 overflow-hidden bg-creme relative">' +
        '<img src="' + img + '" alt="' + String(title).replace(/"/g, "&quot;") + '" class="w-full h-full object-cover group-hover:scale-105 transition duration-500" loading="lazy" onerror="this.onerror=null;this.src=\'/Moroccotripmap/images/home/city-' + city + '.webp\';" />' +
        (cat ? '<span class="absolute top-3 start-3 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-vert text-white shadow">' + cat + '</span>' : '') +
        '</div>' +
        '<div class="p-4 flex-grow"><h3 class="text-base font-bold text-vert group-hover:text-sable transition leading-snug">' + title + '</h3></div>' +
        '</a>'
      );
    }).join("");
  }

  function boot() {
    render(window.__mtmArticlesCache || null);
    var jsonUrl = window.location.pathname.indexOf("/blog/") !== -1 ? "./articles.json" : "blog/articles.json";
    if (window.fetch) {
      fetch(jsonUrl, { cache: "no-store" })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (data) {
          if (Array.isArray(data) && data.length) {
            window.__mtmArticlesCache = data;
            render(data);
          }
        })
        .catch(function () {});
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
  window.addEventListener("languageChanged", function () {
    setTimeout(function () { render(window.__mtmArticlesCache || null); }, 60);
  });
  document.addEventListener("click", function () {
    setTimeout(function () { render(window.__mtmArticlesCache || null); }, 120);
  });
})();
