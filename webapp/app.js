// Telegram Web App init
const tg = window.Telegram?.WebApp;
if (tg) {
  tg.expand();
  tg.ready();
}

// Fargʻona bozorlari mahsulotlari va narxlari (Real narxlar bazasi)
const PRODUCTS_DATA = [
  { id: 1, name: "Kartoshka", cat: "sabzavotlar", unit: "kg", prices: { ulgurji: 4500, markaziy: 5500, kichik_bozor: 6000, mahalla_dokon: 6500, super_market: 7200 } },
  { id: 2, name: "Piyoz", cat: "sabzavotlar", unit: "kg", prices: { ulgurji: 2800, markaziy: 3500, kichik_bozor: 4000, mahalla_dokon: 4500, super_market: 4900 } },
  { id: 3, name: "Sabzi", cat: "sabzavotlar", unit: "kg", prices: { ulgurji: 4000, markaziy: 5000, kichik_bozor: 5500, mahalla_dokon: 6000, super_market: 6800 } },
  { id: 4, name: "Pomidor", cat: "sabzavotlar", unit: "kg", prices: { ulgurji: 14000, markaziy: 17000, kichik_bozor: 19000, mahalla_dokon: 22000, super_market: 24000 } },
  { id: 5, name: "Bodring", cat: "sabzavotlar", unit: "kg", prices: { ulgurji: 12000, markaziy: 15000, kichik_bozor: 17000, mahalla_dokon: 19000, super_market: 21000 } },
  { id: 6, name: "Mol goʻshti", cat: "gosht", unit: "kg", prices: { ulgurji: 105000, markaziy: 118000, kichik_bozor: 122000, mahalla_dokon: 128000, super_market: 140000 } },
  { id: 7, name: "Qoʻy goʻshti", cat: "gosht", unit: "kg", prices: { ulgurji: 112000, markaziy: 125000, kichik_bozor: 128000, mahalla_dokon: 135000, super_market: 150000 } },
  { id: 8, name: "Tovuq goʻshti", cat: "gosht", unit: "kg", prices: { ulgurji: 36000, markaziy: 40000, kichik_bozor: 42000, mahalla_dokon: 44000, super_market: 47000 } },
  { id: 9, name: "Tuxum", cat: "don", unit: "dona", prices: { ulgurji: 1500, markaziy: 1700, kichik_bozor: 1800, mahalla_dokon: 2000, super_market: 2200 } },
  { id: 10, name: "Sut", cat: "sut", unit: "litr", prices: { ulgurji: 7500, markaziy: 8500, kichik_bozor: 9000, mahalla_dokon: 10000, super_market: 11500 } },
  { id: 11, name: "Qatiq", cat: "sut", unit: "litr", prices: { ulgurji: 8500, markaziy: 10000, kichik_bozor: 11000, mahalla_dokon: 12000, super_market: 13500 } },
  { id: 12, name: "Oʻsimlik yogʻi", cat: "don", unit: "litr", prices: { ulgurji: 16500, markaziy: 18000, kichik_bozor: 19000, mahalla_dokon: 21000, super_market: 23000 } },
  { id: 13, name: "Guruch (Alanga)", cat: "don", unit: "kg", prices: { ulgurji: 18000, markaziy: 21000, kichik_bozor: 22000, mahalla_dokon: 24000, super_market: 26000 } },
  { id: 14, name: "Shakar", cat: "don", unit: "kg", prices: { ulgurji: 11500, markaziy: 12500, kichik_bozor: 13000, mahalla_dokon: 14000, super_market: 14500 } },
  { id: 15, name: "Non", cat: "don", unit: "dona", prices: { ulgurji: 2500, markaziy: 3000, kichik_bozor: 3500, mahalla_dokon: 4000, super_market: 4500 } },
  { id: 16, name: "Olma", cat: "mevalar", unit: "kg", prices: { ulgurji: 11000, markaziy: 14000, kichik_bozor: 16000, mahalla_dokon: 18000, super_market: 20000 } },
  { id: 17, name: "Banan", cat: "mevalar", unit: "kg", prices: { ulgurji: 21000, markaziy: 24000, kichik_bozor: 26000, mahalla_dokon: 28000, super_market: 29000 } }
];

const MARKETS = {
  ulgurji: "Ulgurji Bozor (Optom)",
  markaziy: "Markaziy Dehqon Bozori",
  kichik_bozor: "Kichik Bozor (Qirguli)",
  mahalla_dokon: "Mahalla Doʻkoni",
  super_market: "Supermarket (Korzinka)"
};

let cart = {}; // { productId: quantity }
let currentCategory = "barchasi";
let searchQuery = "";

// Elementlar
const productsGrid = document.getElementById("productsGrid");
const cartBadge = document.getElementById("cartBadge");
const cartCount = document.getElementById("cartCount");
const searchInput = document.getElementById("searchInput");
const categoryChips = document.getElementById("categoryChips");

// Render mahsulotlar
function renderProducts() {
  productsGrid.innerHTML = "";

  const filtered = PRODUCTS_DATA.filter(p => {
    const matchesCat = currentCategory === "barchasi" || p.cat === currentCategory;
    const matchesSearch = p.name.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesCat && matchesSearch;
  });

  filtered.forEach(p => {
    const minPrice = Math.min(...Object.values(p.prices));
    const qty = cart[p.id] || 0;

    const card = document.createElement("div");
    card.className = "product-card";
    card.innerHTML = `
      <div>
        <div class="product-name">${p.name}</div>
        <div class="product-prices">
          <div class="price-min">${minPrice.toLocaleString()} soʻm</div>
          <div class="price-unit">${p.unit} uchun</div>
          <span class="market-badge">Ulgurji: ${p.prices.ulgurji.toLocaleString()}</span>
        </div>
      </div>
      <div class="card-actions">
        ${qty === 0 ? `
          <button class="btn-main" style="padding: 6px 12px; margin: 0; font-size: 13px;" onclick="changeQty(${p.id}, 1)">
            + Savatga
          </button>
        ` : `
          <div class="qty-control">
            <button class="btn-qty" onclick="changeQty(${p.id}, -1)">-</button>
            <span class="qty-display">${qty} ${p.unit}</span>
            <button class="btn-qty" onclick="changeQty(${p.id}, 1)">+</button>
          </div>
        `}
      </div>
    `;
    productsGrid.appendChild(card);
  });

  updateCartBadge();
}

function changeQty(productId, delta) {
  const current = cart[productId] || 0;
  const updated = current + delta;

  if (updated <= 0) {
    delete cart[productId];
  } else {
    cart[productId] = updated;
  }

  renderProducts();
  renderComparison();
}

function updateCartBadge() {
  const count = Object.keys(cart).length;
  cartCount.textContent = count;
}

// Tab almashtirish
function switchTab(tab) {
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));

  if (tab === "catalog") {
    document.getElementById("tabCatalog").classList.add("active");
    document.getElementById("catalogView").classList.add("active");
  } else {
    document.getElementById("tabComparison").classList.add("active");
    document.getElementById("comparisonView").classList.add("active");
    renderComparison();
  }
}

// Solishtirish hisoblash
function renderComparison() {
  const listEl = document.getElementById("cartItemsList");
  const cardsEl = document.getElementById("marketCards");

  const cartProductIds = Object.keys(cart);
  if (cartProductIds.length === 0) {
    listEl.innerHTML = `<p class="empty-state">Savatchangiz boʻsh. Mahsulotlar boʻlimidan qoʻshing!</p>`;
    cardsEl.innerHTML = "";
    return;
  }

  // Ro'yxat
  listEl.innerHTML = "";
  cartProductIds.forEach(id => {
    const p = PRODUCTS_DATA.find(item => item.id == id);
    const row = document.createElement("div");
    row.className = "cart-item-row";
    row.innerHTML = `
      <span><strong>${p.name}</strong> (${cart[id]} ${p.unit})</span>
      <span style="color: var(--hint-color); font-size: 13px;">${(p.prices.ulgurji * cart[id]).toLocaleString()} soʻmdan</span>
    `;
    listEl.appendChild(row);
  });

  // Har bir bozor bo'yicha hisoblash
  const totals = {};
  Object.keys(MARKETS).forEach(m => totals[m] = 0);

  cartProductIds.forEach(id => {
    const p = PRODUCTS_DATA.find(item => item.id == id);
    const qty = cart[id];
    Object.keys(MARKETS).forEach(m => {
      totals[m] += (p.prices[m] || p.prices.markaziy) * qty;
    });
  });

  const minTotal = Math.min(...Object.values(totals));
  const maxTotal = Math.max(...Object.values(totals));
  const maxSavings = maxTotal - minTotal;

  cardsEl.innerHTML = "";
  Object.entries(totals).sort((a, b) => a[1] - b[1]).forEach(([marketKey, total], index) => {
    const isBest = index === 0;
    const diff = total - minTotal;

    const card = document.createElement("div");
    card.className = `market-card ${isBest ? "best-price" : ""}`;
    card.innerHTML = `
      <div>
        <div class="market-title">${MARKETS[marketKey]}</div>
        ${isBest ? `<div class="market-savings">✅ Eng arzon! (${maxSavings.toLocaleString()} soʻm tejash)</div>` : `<div style="font-size: 12px; color: var(--hint-color)">+${diff.toLocaleString()} soʻm qimmatroq</div>`}
      </div>
      <div class="market-total">${total.toLocaleString()} soʻm</div>
    `;
    cardsEl.appendChild(card);
  });
}

// Telegramga yuborish
function sendListToTelegram() {
  const items = [];
  Object.keys(cart).forEach(id => {
    const p = PRODUCTS_DATA.find(item => item.id == id);
    items.push(`${cart[id]} ${p.unit} ${p.name.toLowerCase()}`);
  });

  if (items.length === 0) {
    alert("Iltimos, avval mahsulot tanlang!");
    return;
  }

  const text = items.join(", ");

  if (tg && tg.sendData) {
    tg.sendData(text);
  } else {
    // Brauzerda test uchun
    alert("Botga yuboriladigan xarid roʻyxati:\n" + text);
  }
}

// Event listenerlar
searchInput.addEventListener("input", (e) => {
  searchQuery = e.target.value;
  renderProducts();
});

categoryChips.addEventListener("click", (e) => {
  if (e.target.classList.contains("chip")) {
    document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
    e.target.classList.add("active");
    currentCategory = e.target.dataset.cat;
    renderProducts();
  }
});

cartBadge.addEventListener("click", () => {
  switchTab("comparison");
});

// Boshlang'ich render
renderProducts();
