(function () {
  const dataEl = document.getElementById("mtm-blog-data");
  if (!dataEl) return;
  let data;
  try {
    data = JSON.parse(dataEl.textContent || "{}");
  } catch (_) {
    return;
  }

  const searchEl = document.getElementById("mtm-search");
  const cityEl = document.getElementById("mtm-city");
  const tagsWrap = document.getElementById("mtm-tags");
  const gridEl = document.getElementById("mtm-grid");
  const countEl = document.getElementById("mtm-count");
  let activeTag = "";

  const esc = (s) =>
    String(s || "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    }[c]));

  function getFilteredArticles() {
    const q = (searchEl && searchEl.value ? searchEl.value : "").trim().toLowerCase();
    const city = cityEl && cityEl.value ? cityEl.value : "";
    const list = Array.isArray(data && data.articles) ? data.articles : [];
    return list.filter((a) => {
      const matchCity = !city || a.city_key === city;
      const tags = Array.isArray(a.tags_key) ? a.tags_key : [];
      const matchTag = !activeTag || tags.includes(activeTag);
      const hay = [a.title, a.excerpt, a.city_key, ...tags].join(" ").toLowerCase();
      const matchQ = !q || hay.includes(q);
      return matchCity && matchTag && matchQ;
    });
  }

  function renderCards() {
    if (!gridEl) return;
    const items = getFilteredArticles();
    const labels = (data && data.labels) || {};
    const isAr = (data && data.lang) === "ar" || document.documentElement.dir === "rtl";
    const readMore = esc(isAr ? "اقرأ المقال" : (labels.read_more || "Read article"));
    const cityMap = (data && data.cities) || {};

    if (countEl) {
      const isAr = (data && data.lang) === "ar" || document.documentElement.dir === "rtl";
      const tpl = isAr ? "مقالات معروضة" : (labels.showing || "articles shown");
      countEl.textContent = isAr ? `${tpl} ${items.length}` : `${items.length} ${tpl}`;
    }

    if (!items.length) {
      gridEl.innerHTML = `<p class="col-span-full text-center text-texte/70 py-8">${esc(isAr ? "لا توجد مقالات مطابقة لهذه الفلاتر." : (labels.empty || "No articles match these filters."))}</p>`;
      return;
    }

    gridEl.innerHTML = items.map((a) => {
      const href = esc(a.href || `${a.slug}.html`);
      const hero = esc(a.hero || `${data.base || "/Moroccotripmap"}/images/logo.webp`);
      const title = esc(a.title || a.slug || "");
      const excerpt = esc(a.excerpt || "");
      const date = esc(a.date || "");
      const readTime = esc(a.read_time || "");
      const cityLabel = esc(cityMap[a.city_key] || a.city_key || "");
      return `
        <article class="bg-white rounded-2xl border border-sable/40 overflow-hidden shadow-sm hover:shadow-md transition flex flex-col">
          <a href="${href}" class="block aspect-[16/10] overflow-hidden bg-creme">
            <img src="${hero}" alt="${title}" loading="lazy" class="w-full h-full object-cover hover:scale-105 transition duration-300" />
          </a>
          <div class="p-5 flex-1 flex flex-col justify-between gap-4">
            <div class="space-y-2">
              <div class="flex items-center justify-between text-xs text-texte/65">
                <span>${cityLabel}</span>
                <span>${date}</span>
              </div>
              <h2 class="text-lg font-bold text-sombre leading-snug">
                <a href="${href}" class="hover:text-terracotta transition">${title}</a>
              </h2>
              <p class="text-sm text-texte/80 line-clamp-3">${excerpt}</p>
            </div>
            <div class="flex items-center justify-between pt-2 border-t border-sable/20 text-xs">
              <span class="text-texte/60">${readTime}</span>
              <a href="${href}" class="font-semibold text-terracotta hover:underline">${isAr ? "← " + readMore : readMore + " →"}</a>
            </div>
          </div>
        </article>
      `;
    }).join("");
  }

  if (tagsWrap) {
    tagsWrap.querySelectorAll("[data-tag]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = btn.getAttribute("data-tag") || "";
        activeTag = activeTag === val ? "" : val;
        tagsWrap.querySelectorAll("[data-tag]").forEach((b) => {
          b.classList.toggle("ring-2", b.getAttribute("data-tag") === activeTag && activeTag !== "");
        });
        renderCards();
      });
    });
  }
  if (searchEl) searchEl.addEventListener("input", renderCards);
  if (cityEl) cityEl.addEventListener("change", renderCards);
  renderCards();
})();
