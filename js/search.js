// --- Données globales du site : Villes + Places uniquement (sans Where to stay ni Where to eat) ---
const searchData = [
    // --- 1. VILLES / DESTINATIONS ---
    { name: "Marrakech", arabicName: "مراكش", type: "Ville", url: "marrakech.html", tags: ["marrakech", "medina", "palaces", "desert", "imperial", "riad", "مراكش", "مدينة"] },
    { name: "Chefchaouen", arabicName: "شفشاون", type: "Ville", url: "chefchaouen.html", tags: ["chefchaouen", "blue pearl", "rif", "mountains", "bleu", "شفشاون", "المدينة الزرقاء"] },
    { name: "Fes", arabicName: "فاس", type: "Ville", url: "fes.html", tags: ["fes", "fès", "medina", "cultural", "spiritual", "فاس"] },
    { name: "Casablanca", arabicName: "الدار البيضاء", type: "Ville", url: "casablanca.html", tags: ["casablanca", "economic", "largest city", "mosque", "الدار البيضاء", "كازا"] },
    { name: "Essaouira", arabicName: "الصويرة", type: "Ville", url: "essaouira.html", tags: ["essaouira", "coast", "windy", "seafood", "beach", "الصويرة"] },
    { name: "Agadir", arabicName: "أكادير", type: "Ville", url: "agadir.html", tags: ["agadir", "beach", "resort", "sun", "ocean", "أكادير"] },
    { name: "Tangier", arabicName: "طنجة", type: "Ville", url: "tanger.html", tags: ["tangier", "tanger", "strait", "gateway", "north", "طنجة"] },
    { name: "Ouarzazate", arabicName: "ورزازات", type: "Ville", url: "ouarzazate.html", tags: ["ouarzazate", "desert", "kasbah", "cinematic", "sahara", "ورزازات"] },
    { name: "Kenitra", arabicName: "القنيطرة", type: "Ville", url: "kenitra.html", tags: ["kenitra", "gharba", "atlantic", "mehdiya", "lac sidi boughaba", "القنيطرة", "المهدية"] },
    { name: "Sale", arabicName: "سلا", type: "Ville", url: "sale.html", tags: ["sale", "salé", "bouregreg", "atlantic", "medina", "سلا"] },
    { name: "Rabat", arabicName: "الرباط", type: "Ville", url: "rabat.html", tags: ["rabat", "capital", "imperial", "gardens", "الرباط"] },
    { name: "Meknes", arabicName: "مكناس", type: "Ville", url: "meknes.html", tags: ["meknes", "imperial", "gates", "roman", "volubilis", "مكناس"] },
    { name: "Tetouan", arabicName: "تطوان", type: "Ville", url: "tetouan.html", tags: ["tetouan", "mediterranean", "andalusian", "rif", "تطوان"] },
    { name: "Ifrane", arabicName: "إفران", type: "Ville", url: "ifrane.html", tags: ["ifrane", "atlas", "alpine", "snow", "cedar", "إفران"] },
    { name: "El Jadida", arabicName: "الجديدة", type: "Ville", url: "el-jadida.html", tags: ["el jadida", "jadida", "portuguese", "fort", "الجديدة"] },
    { name: "Taroudant", arabicName: "تارودانت", type: "Ville", url: "taroudant.html", tags: ["taroudant", "souss", "ramparts", "souks", "تارودانت"] },
    { name: "Boujdour", arabicName: "بوجدور", type: "Ville", url: "boujdour.html", tags: ["boujdour", "bojador", "atlantic", "sahara", "southern provinces", "بوجدور"] },
    { name: "Smara", arabicName: "السمارة", type: "Ville", url: "smara.html", tags: ["smara", "esmara", "sahara", "desert", "southern provinces", "السمارة"] },
    { name: "Dakhla", arabicName: "الداخلة", type: "Ville", url: "dakhla.html", tags: ["dakhla", "lagoon", "kitesurf", "south", "sahara", "الداخلة"] },
    { name: "Al Hoceima", arabicName: "الحسيمة", type: "Ville", url: "al-hoceima.html", tags: ["al hoceima", "hoceima", "turquoise", "mediterranean", "beach", "الحسيمة"] },
    { name: "Nador", arabicName: "الناظور", type: "Ville", url: "nador.html", tags: ["nador", "mar chica", "lagoon", "mediterranean", "الناظور"] },
    { name: "Zagora", arabicName: "زاكورة", type: "Ville", url: "zagora.html", tags: ["zagora", "draa valley", "palm", "desert", "زاكورة"] },
    { name: "Safi", arabicName: "آسفي", type: "Ville", url: "safi.html", tags: ["safi", "pottery", "coast", "fortress", "آسفي"] },
    { name: "Laayoune", arabicName: "العيون", type: "Ville", url: "laayoune.html", tags: ["laayoune", "sahara", "atlantic", "sahrawi", "العيون"] },
    { name: "Merzouga", arabicName: "مرزوكة", type: "Ville", url: "merzouga.html", tags: ["merzouga", "desert", "dunes", "sahara", "erg chebbi", "camp", "مرزوكة"] },
    { name: "Azilal", arabicName: "أزيلال", type: "Ville", url: "azilal.html", tags: ["azilal", "ouzoud", "waterfalls", "atlas", "أزيلال"] },
    { name: "Tinghir", arabicName: "تنغير", type: "Ville", url: "tinghir.html", tags: ["tinghir", "todra", "gorge", "canyon", "oasis", "تنغير"] },
    { name: "Oujda", arabicName: "وجدة", type: "Ville", url: "oujda.html", tags: ["oujda", "saidia", "east", "mediterranean", "وجدة", "السعيدية"] },
    { name: "Asilah", arabicName: "أصيلة", type: "Ville", url: "asilah.html", tags: ["asilah", "white medina", "murals", "atlantic", "أصيلة"] },
    { name: "Erfoud", arabicName: "أرفود", type: "Ville", url: "erfoud.html", tags: ["erfoud", "fossils", "dates", "merzouga gateway", "أرفود"] },
    { name: "Tiznit", arabicName: "تيزنيت", type: "Ville", url: "tiznit.html", tags: ["tiznit", "silver", "ramparts", "south", "تيزنيت"] },
    { name: "Sidi Ifni", arabicName: "سيدي إفني", type: "Ville", url: "sidi-ifni.html", tags: ["sidi ifni", "legzira", "arches", "art deco", "mirleft", "سيدي إفني"] },
    { name: "Guelmim", arabicName: "كلميم", type: "Ville", url: "guelmim.html", tags: ["guelmim", "camel market", "sahara gateway", "كلميم"] },
    { name: "Oualidia", arabicName: "الوليدية", type: "Ville", url: "oualidia.html", tags: ["oualidia", "lagoon", "oysters", "beach", "الوليدية"] },
    { name: "Azrou", arabicName: "أزرو", type: "Ville", url: "azrou.html", tags: ["azrou", "cedar forest", "macaques", "middle atlas", "أزرو"] },
    { name: "Sefrou", arabicName: "صفرو", type: "Ville", url: "sefrou.html", tags: ["sefrou", "waterfalls", "medina", "cherry", "صفرو"] },
    { name: "Errachidia", arabicName: "الرشيدية", type: "Ville", url: "errachidia.html", tags: ["errachidia", "desert hub", "kasbahs", "الرشيدية"] },
    { name: "Larache", arabicName: "العرايش", type: "Ville", url: "larache.html", tags: ["larache", "lixus", "atlantic", "medina", "العرايش"] },
    { name: "Beni Mellal", arabicName: "بني ملال", type: "Ville", url: "beni-mellal.html", tags: ["beni mellal", "middle atlas", "ouzoud", "بني ملال"] },
    { name: "Figuig", arabicName: "فجيج", type: "Ville", url: "figuig.html", tags: ["figuig", "oasis", "ksour", "east", "فجيج"] },
    { name: "Midelt", arabicName: "ميدلت", type: "Ville", url: "midelt.html", tags: ["midelt", "apples", "atlas passes", "ميدلت"] },
    { name: "Imilchil", arabicName: "إملشيل", type: "Ville", url: "imilchil.html", tags: ["imilchil", "lakes", "high atlas", "wedding festival", "إملشيل"] }
];

let globalSearchCatalog = searchData.slice();

function normalizeStr(str) {
    return (str || "")
        .toString()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase()
        .trim();
}

function isAllowedType(typeStr) {
    const t = normalizeStr(typeStr);
    return t === "ville" || t === "lieu";
}

(function loadPlacesSearchIndex() {
    const scriptEl = document.querySelector('script[src*="js/search.js"]');
    let basePrefix = "";
    if (scriptEl && scriptEl.getAttribute("src")) {
        const srcAttr = scriptEl.getAttribute("src");
        if (srcAttr.startsWith("../")) {
            basePrefix = "../";
        }
    }

    fetch(basePrefix + "data/search-index.json")
        .then(resp => resp.ok ? resp.json() : [])
        .then(extraItems => {
            if (!Array.isArray(extraItems) || extraItems.length === 0) return;
            const seen = new Set(
                globalSearchCatalog.map(it => `${normalizeStr(it.name)}|${normalizeStr(it.type)}|${it.url}`)
            );
            extraItems.forEach(item => {
                if (!item || !item.name || !item.url) return;
                if (!isAllowedType(item.type)) return;
                const resolvedUrl = (!item.url.startsWith("http") && basePrefix)
                    ? basePrefix + item.url.replace(/^\.\//, "")
                    : item.url;
                const key = `${normalizeStr(item.name)}|${normalizeStr(item.type)}|${resolvedUrl}`;
                if (!seen.has(key)) {
                    seen.add(key);
                    globalSearchCatalog.push({
                        name: item.name,
                        arabicName: item.arabicName || "",
                        type: "Lieu",
                        url: resolvedUrl,
                        city: item.city || "",
                        tags: Array.isArray(item.tags) ? item.tags : []
                    });
                }
            });
        })
        .catch(() => {});
})();

document.addEventListener('DOMContentLoaded', function () {
    const searchInput = document.getElementById('searchInput');
    const resultsContainer = document.getElementById('searchResults');
    const cityCards = document.querySelectorAll('.city-card');

    if (searchInput) {
        searchInput.addEventListener('input', function (e) {
            const rawInput = e.target.value.trim();
            const input = normalizeStr(rawInput);

            if (!resultsContainer) return;
            resultsContainer.innerHTML = '';

            if (input.length < 1) {
                resultsContainer.style.display = 'none';
                cityCards.forEach(card => card.style.display = 'block');
                return;
            }

            const filtered = globalSearchCatalog.filter(item => {
                if (!isAllowedType(item.type)) return false;
                const nameMatch = normalizeStr(item.name).includes(input);
                const arMatch = item.arabicName && item.arabicName.includes(rawInput);
                const cityMatch = item.city && normalizeStr(item.city).includes(input);
                const tagMatch = Array.isArray(item.tags) && item.tags.some(tag => normalizeStr(tag).includes(input));
                return nameMatch || arMatch || cityMatch || tagMatch;
            });

            if (filtered.length > 0) {
                filtered.slice(0, 14).forEach(item => {
                    const link = document.createElement('a');
                    link.href = item.url;
                    link.className = "block px-4 py-3 hover:bg-creme hover:text-vert transition border-b border-gray-100 last:border-none flex justify-between items-center gap-3";

                    const typeBadge = `<span class="text-[10px] font-bold bg-sable/20 text-sable px-2 py-0.5 rounded uppercase shrink-0">${item.type}</span>`;
                    const cityMeta = item.city
                        ? `<span class="text-[11px] text-gray-400 ml-2">${item.city}</span>`
                        : '';

                    link.innerHTML = `
                        <div class="min-w-0">
                            <span class="font-semibold text-vert">${item.name}</span>
                            ${item.arabicName ? `<span class="text-xs text-gray-400 ml-2">(${item.arabicName})</span>` : ''}
                            ${cityMeta}
                        </div>
                        <div class="flex items-center gap-2 shrink-0">
                            ${typeBadge}
                            <span class="text-xs text-gray-400">🔗</span>
                        </div>
                    `;
                    resultsContainer.appendChild(link);
                });
                resultsContainer.style.display = 'block';
            } else {
                resultsContainer.style.display = 'none';
            }

            if (cityCards.length > 0) {
                cityCards.forEach(card => {
                    const textContent = normalizeStr(card.innerText);
                    card.style.display = textContent.includes(input) ? 'block' : 'none';
                });
            }
        });
    }

    document.addEventListener('click', function (e) {
        if (searchInput && resultsContainer && !searchInput.contains(e.target) && !resultsContainer.contains(e.target)) {
            resultsContainer.style.display = 'none';
        }
    });
});
