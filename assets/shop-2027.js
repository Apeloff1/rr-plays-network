/* RR Plays 2027 Dual-Store Cart, Pricing & Shipping Calculator Engine */
(function(){
  "use strict";

  var PAYMENT_SYSTEM_LIVE = false;
  var CART_KEY = "rr_shop_cart_v2027";
  var PREF_KEY = "rr_shop_prefs_v2027";
  var ROOT = (document.documentElement.getAttribute("data-root") || "/rr-plays-network").replace(/\/+$/, "");

  var ITEM_FACTOR = 1.15;
  var SHIP_FACTOR = 2.0;
  var STANDARD_KG = 0.35;
  var HANDLING_EUR = 5.0;

  var DEFAULT_RATES = {
    standard_parcel_kg: 0.35,
    handling_fee_eur: 5.0,
    fx_from_usd: { USD: 1.0, EUR: 0.9259, NOK: 10.60 },
    fx_from_eur: { EUR: 1.0, USD: 1.08, NOK: 11.45 },
    destinations: {
      NO: {
        code: "NO", label: "Norway & Nordics", vat_rate: 0.25, vat_label: "MVA (25%)",
        co_note: "c/o addressing supported by Bring/Posten & DHL Express where recipient name is included.",
        tiers: {
          mail:    { id: "mail",    label: "Mail",    courier: "Flat Export Tracked Mail",       base_rate_usd: 17.66, transit_days_min: 6,  transit_days_max: 15, eta_days_min: 8,  eta_days_max: 20 },
          parcel:  { id: "parcel",  label: "Parcel",  courier: "DHL eCommerce Parcel Standard",  base_rate_usd: 25.70, transit_days_min: 10, transit_days_max: 13, eta_days_min: 12, eta_days_max: 18 },
          express: { id: "express", label: "Express", courier: "DHL Express Worldwide",          base_rate_usd: 39.35, transit_days_min: 2,  transit_days_max: 2,  eta_days_min: 4,  eta_days_max: 6 }
        }
      },
      EU: {
        code: "EU", label: "UK & Europe", vat_rate: 0.20, vat_label: "VAT (20%)",
        co_note: "c/o addressing supported across EU/UK postal & DHL networks when household name is listed.",
        tiers: {
          mail:    { id: "mail",    label: "Mail",    courier: "ePost Global Priority Packet Tracked", base_rate_usd: 5.89,  transit_days_min: 10, transit_days_max: 13, eta_days_min: 12, eta_days_max: 18 },
          parcel:  { id: "parcel",  label: "Parcel",  courier: "DHL eCommerce Parcel Standard",        base_rate_usd: 18.11, transit_days_min: 10, transit_days_max: 13, eta_days_min: 12, eta_days_max: 17 },
          express: { id: "express", label: "Express", courier: "DHL Express Worldwide",                base_rate_usd: 33.31, transit_days_min: 2,  transit_days_max: 2,  eta_days_min: 4,  eta_days_max: 6 }
        }
      },
      US: {
        code: "US", label: "United States", vat_rate: 0.08, vat_label: "Est. Sales Tax (8%)",
        co_note: "c/o addressing supported on USPS & FedEx residential/commercial deliveries.",
        tiers: {
          mail:    { id: "mail",    label: "Mail",    courier: "USPS Ground Advantage", base_rate_usd: 8.68,  transit_days_min: 2, transit_days_max: 5, eta_days_min: 4, eta_days_max: 9 },
          parcel:  { id: "parcel",  label: "Parcel",  courier: "USPS Priority Mail",    base_rate_usd: 14.33, transit_days_min: 1, transit_days_max: 3, eta_days_min: 3, eta_days_max: 7 },
          express: { id: "express", label: "Express", courier: "FedEx 2Day",            base_rate_usd: 30.47, transit_days_min: 2, transit_days_max: 2, eta_days_min: 3, eta_days_max: 5 }
        }
      },
      INTL: {
        code: "INTL", label: "International", vat_rate: 0.15, vat_label: "Est. Import VAT (15%)",
        co_note: "c/o addressing supported where destination postal or DHL courier regulations permit.",
        tiers: {
          mail:    { id: "mail",    label: "Mail",    courier: "Flat Export Tracked Mail",      base_rate_usd: 17.66, transit_days_min: 8,  transit_days_max: 18, eta_days_min: 10, eta_days_max: 22 },
          parcel:  { id: "parcel",  label: "Parcel",  courier: "DHL eCommerce Parcel Standard", base_rate_usd: 25.70, transit_days_min: 10, transit_days_max: 15, eta_days_min: 12, eta_days_max: 20 },
          express: { id: "express", label: "Express", courier: "DHL Express Worldwide",         base_rate_usd: 39.35, transit_days_min: 2,  transit_days_max: 4,  eta_days_min: 4,  eta_days_max: 7 }
        }
      }
    }
  };

  var rates = DEFAULT_RATES;
  var catalogIndex = {};

  function r2(n){ return Math.round((Number(n) + Number.EPSILON) * 100) / 100; }
  function esc(s){
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function loadCart(){
    try {
      var raw = localStorage.getItem(CART_KEY);
      var arr = raw ? JSON.parse(raw) : [];
      return Array.isArray(arr) ? arr.filter(function(x){ return x && x.id && x.qty > 0; }) : [];
    } catch (e) { return []; }
  }
  function saveCart(arr){
    try { localStorage.setItem(CART_KEY, JSON.stringify(arr)); } catch (e) {}
  }

  function loadPrefs(){
    var def = { currency: "EUR", dest: "NO", tier: "parcel", co: "" };
    try {
      var raw = localStorage.getItem(PREF_KEY);
      var p = raw ? JSON.parse(raw) : {};
      return {
        currency: (p.currency === "USD" || p.currency === "EUR" || p.currency === "NOK") ? p.currency : def.currency,
        dest: rates.destinations[p.dest] ? p.dest : def.dest,
        tier: (p.tier === "mail" || p.tier === "parcel" || p.tier === "express") ? p.tier : def.tier,
        co: typeof p.co === "string" ? p.co.slice(0, 80) : ""
      };
    } catch (e) { return def; }
  }
  function savePrefs(p){
    try { localStorage.setItem(PREF_KEY, JSON.stringify(p)); } catch (e) {}
  }

  var cart = loadCart();
  var prefs = loadPrefs();

  function itemUnitUsd(baseUsd){
    return r2(Number(baseUsd) * ITEM_FACTOR);
  }

  function weightFactor(totalKg){
    var w = Math.max(0, Number(totalKg) || 0);
    if (w <= STANDARD_KG) return 1.0;
    return 1.0 + (w - STANDARD_KG) * 0.45;
  }

  function shippingUsd(destCode, tierId, totalKg){
    var d = rates.destinations[destCode] || rates.destinations.NO;
    var t = d.tiers[tierId] || d.tiers.parcel;
    return r2(Number(t.base_rate_usd) * SHIP_FACTOR * weightFactor(totalKg));
  }

  function fromUsd(usd, currency){
    var fx = (rates.fx_from_usd && rates.fx_from_usd[currency]) || 1.0;
    return r2(Number(usd) * fx);
  }

  function handlingInCurrency(currency){
    var fx = (rates.fx_from_eur && rates.fx_from_eur[currency]) || 1.0;
    return r2((rates.handling_fee_eur || HANDLING_EUR) * fx);
  }

  function fmtMoney(amount, currency){
    var n = r2(amount).toFixed(2);
    if (currency === "EUR") return "\u20ac" + n;
    if (currency === "NOK") return n + " kr";
    return "$" + n;
  }

  function computeOrder(items, destCode, tierId, currency){
    var d = rates.destinations[destCode] || rates.destinations.NO;
    var t = d.tiers[tierId] || d.tiers.parcel;
    var itemCount = 0;
    var totalKg = 0;
    var subtotalUsd = 0;
    var dMin = 99, dMax = 0;

    items.forEach(function(it){
      var qty = Math.max(1, parseInt(it.qty, 10) || 1);
      itemCount += qty;
      totalKg += (Number(it.weight_kg) || 0.35) * qty;
      subtotalUsd += itemUnitUsd(it.base_price_usd) * qty;
      var mn = Number(it.dispatch_days_min) || 2;
      var mx = Number(it.dispatch_days_max) || 4;
      if (mn < dMin) dMin = mn;
      if (mx > dMax) dMax = mx;
    });

    if (itemCount === 0) {
      dMin = 2; dMax = 4;
      var previewShipUsd = shippingUsd(destCode, tierId, STANDARD_KG);
      return {
        empty: true,
        itemCount: 0,
        totalKg: 0,
        subtotal: 0,
        shipping: 0,
        previewShipping: fromUsd(previewShipUsd, currency),
        handling: 0,
        previewHandling: handlingInCurrency(currency),
        vat: 0,
        vatRate: d.vat_rate,
        vatLabel: d.vat_label,
        grandTotal: 0,
        dest: d,
        tier: t,
        dispatchMin: dMin,
        dispatchMax: dMax,
        etaMin: t.eta_days_min,
        etaMax: t.eta_days_max,
        currency: currency
      };
    }

    var subtotal = fromUsd(r2(subtotalUsd), currency);
    var shipUsd = shippingUsd(destCode, tierId, totalKg);
    var shipping = fromUsd(shipUsd, currency);
    var handling = handlingInCurrency(currency);
    var taxable = r2(subtotal + shipping + handling);
    var vat = r2(taxable * d.vat_rate);
    var grandTotal = r2(subtotal + shipping + handling + vat);
    var etaMin = dMin + t.transit_days_min;
    var etaMax = dMax + t.transit_days_max;

    return {
      empty: false,
      itemCount: itemCount,
      totalKg: r2(totalKg),
      subtotal: subtotal,
      shipping: shipping,
      previewShipping: shipping,
      handling: handling,
      previewHandling: handling,
      vat: vat,
      vatRate: d.vat_rate,
      vatLabel: d.vat_label,
      grandTotal: grandTotal,
      dest: d,
      tier: t,
      dispatchMin: dMin,
      dispatchMax: dMax,
      etaMin: etaMin,
      etaMax: etaMax,
      currency: currency
    };
  }

  function addItem(item){
    if (!item || !item.id || item.stock_status === "archived" || item.stock_status === "out_of_stock") return;
    var existing = null;
    for (var i = 0; i < cart.length; i++) {
      if (cart[i].id === item.id) { existing = cart[i]; break; }
    }
    if (existing) {
      existing.qty = Math.min(25, (existing.qty || 1) + 1);
    } else {
      cart.push({
        id: item.id,
        name: item.name,
        shop: item.shop || "reseller",
        base_price_usd: Number(item.base_price_usd) || 19.99,
        weight_kg: Number(item.weight_kg) || 0.35,
        vendor_mor: item.vendor_mor || item.merchant || "Verified Partner (MoR)",
        dispatch_days_min: Number(item.dispatch_days_min) || 2,
        dispatch_days_max: Number(item.dispatch_days_max) || 4,
        image: item.image || (ROOT + "/media/cards/home.jpg"),
        qty: 1
      });
    }
    saveCart(cart);
    syncUI();
    openDrawer();
  }

  function updateQty(id, delta){
    for (var i = 0; i < cart.length; i++) {
      if (cart[i].id === id) {
        cart[i].qty += delta;
        if (cart[i].qty <= 0) cart.splice(i, 1);
        break;
      }
    }
    saveCart(cart);
    syncUI();
  }

  function removeItem(id){
    cart = cart.filter(function(x){ return x.id !== id; });
    saveCart(cart);
    syncUI();
  }

  function clearCart(){
    cart = [];
    saveCart(cart);
    syncUI();
  }

  function updateVisiblePrices(){
    var nodes = document.querySelectorAll("[data-rr-base-usd]");
    nodes.forEach(function(el){
      var base = Number(el.getAttribute("data-rr-base-usd"));
      if (!isNaN(base) && base > 0) {
        var unitUsd = itemUnitUsd(base);
        el.textContent = fmtMoney(fromUsd(unitUsd, prefs.currency), prefs.currency);
      }
    });
  }

  function renderTierButtons(destCode, activeTier, totalKg, currency){
    var d = rates.destinations[destCode] || rates.destinations.NO;
    var kg = totalKg > 0 ? totalKg : STANDARD_KG;
    return ["mail", "parcel", "express"].map(function(tid){
      var t = d.tiers[tid];
      var sUsd = shippingUsd(destCode, tid, kg);
      var sCur = fromUsd(sUsd, currency);
      var pressed = activeTier === tid ? "true" : "false";
      return (
        '<button type="button" class="rr-tier-btn' + (activeTier === tid ? " is-active" : "") + '" data-rr-tier="' + tid + '" aria-pressed="' + pressed + '">' +
          '<span class="rr-tier-top"><strong>' + esc(t.label) + '</strong><span>' + esc(fmtMoney(sCur, currency)) + '</span></span>' +
          '<span class="rr-tier-meta">' + esc(t.courier) + ' · ' + t.transit_days_min + (t.transit_days_max > t.transit_days_min ? "–" + t.transit_days_max : "") + 'd transit</span>' +
        '</button>'
      );
    }).join("");
  }

  function renderCurrencyPills(active){
    return ["EUR", "USD", "NOK"].map(function(c){
      var lbl = c === "EUR" ? "EUR €" : (c === "USD" ? "USD $" : "NOK kr");
      return '<button type="button" class="rr-cur-btn' + (active === c ? " is-active" : "") + '" data-rr-cur="' + c + '" aria-pressed="' + (active === c ? "true" : "false") + '">' + lbl + '</button>';
    }).join("");
  }

  function renderDestOptions(active){
    return ["NO", "EU", "US", "INTL"].map(function(code){
      var d = rates.destinations[code];
      return '<option value="' + code + '"' + (active === code ? " selected" : "") + '>' + esc(d.label) + '</option>';
    }).join("");
  }

  function renderInlineCalculator(){
    var host = document.querySelector("[data-rr-inline-calc]");
    if (!host) return;
    var calc = computeOrder(cart, prefs.dest, prefs.tier, prefs.currency);
    var previewMode = calc.empty;
    var sampleSub = previewMode ? fromUsd(itemUnitUsd(49.99), prefs.currency) : calc.subtotal;
    var shipVal = previewMode ? calc.previewShipping : calc.shipping;
    var handVal = previewMode ? calc.previewHandling : calc.handling;
    var vatVal = previewMode ? r2(r2(sampleSub + shipVal + handVal) * calc.vatRate) : calc.vat;
    var totalVal = previewMode ? r2(sampleSub + shipVal + handVal + vatVal) : calc.grandTotal;
    var etaText = calc.etaMin + "–" + calc.etaMax + " business days";

    host.innerHTML =
      '<div class="rr-calc-head">' +
        '<div>' +
          '<span class="ea-kicker">Live Order &amp; Shipping Calculator · Easyship Carrier Rates</span>' +
          '<h2>Estimate Shipping, VAT &amp; Delivery Window</h2>' +
        '</div>' +
        '<div class="rr-cur-group" role="group" aria-label="Display currency">' + renderCurrencyPills(prefs.currency) + '</div>' +
      '</div>' +
      '<div class="rr-calc-grid">' +
        '<div class="rr-calc-controls">' +
          '<label class="rr-field"><span>Destination Region</span>' +
            '<select data-rr-dest aria-label="Shipping destination">' + renderDestOptions(prefs.dest) + '</select>' +
          '</label>' +
          '<div class="rr-field"><span>Shipping Speed (Mail · Parcel · Express)</span>' +
            '<div class="rr-tier-grid">' + renderTierButtons(prefs.dest, prefs.tier, calc.totalKg, prefs.currency) + '</div>' +
          '</div>' +
          '<label class="rr-field"><span>Optional c/o Recipient Line</span>' +
            '<input type="text" data-rr-co placeholder="e.g. c/o Alex Rivera" value="' + esc(prefs.co) + '" maxlength="80">' +
            '<small class="rr-co-note">' + esc(calc.dest.co_note) + (prefs.co ? ' · Preview: <strong>c/o ' + esc(prefs.co) + '</strong>' : '') + '</small>' +
          '</label>' +
        '</div>' +
        '<div class="rr-calc-summary">' +
          '<div class="rr-calc-mode">' + (previewMode ? 'Sample 1-item estimate (0.35 kg) — add items to calculate your live cart' : 'Live Cart (' + calc.itemCount + ' ' + (calc.itemCount === 1 ? 'item' : 'items') + ' · ' + calc.totalKg.toFixed(2) + ' kg)') + '</div>' +
          '<dl class="rr-totals">' +
            '<div><dt>Items Subtotal</dt><dd>' + esc(fmtMoney(sampleSub, prefs.currency)) + '</dd></div>' +
            '<div><dt>Shipping (' + esc(calc.tier.label) + ' · ' + esc(calc.tier.courier) + ')</dt><dd>' + esc(fmtMoney(shipVal, prefs.currency)) + '</dd></div>' +
            '<div><dt>Handling Fee (Flat €5.00)</dt><dd>' + esc(fmtMoney(handVal, prefs.currency)) + '</dd></div>' +
            '<div><dt>' + esc(calc.vatLabel) + '</dt><dd>' + esc(fmtMoney(vatVal, prefs.currency)) + '</dd></div>' +
            '<div class="rr-grand"><dt>Estimated Total</dt><dd>' + esc(fmtMoney(totalVal, prefs.currency)) + '</dd></div>' +
          '</dl>' +
          '<div class="rr-eta-box">' +
            '<strong>Realistic Send &amp; Delivery Window: ' + esc(etaText) + '</strong>' +
            '<span>Vendor warehouse dispatch: ' + calc.dispatchMin + '–' + calc.dispatchMax + ' business days · Carrier transit: ' + calc.tier.transit_days_min + (calc.tier.transit_days_max > calc.tier.transit_days_min ? '–' + calc.tier.transit_days_max : '') + ' business days.</span>' +
          '</div>' +
          '<div class="rr-calc-actions">' +
            '<button type="button" class="btn" data-rr-cart-open>Open Cart Drawer (' + calc.itemCount + ')</button>' +
          '</div>' +
        '</div>' +
      '</div>';
  }

  function ensureDrawer(){
    if (document.getElementById("rr-cart-drawer")) return;
    var backdrop = document.createElement("div");
    backdrop.id = "rr-cart-backdrop";
    backdrop.className = "rr-cart-backdrop";
    backdrop.hidden = true;
    backdrop.addEventListener("click", closeDrawer);

    var drawer = document.createElement("aside");
    drawer.id = "rr-cart-drawer";
    drawer.className = "rr-cart-drawer";
    drawer.setAttribute("role", "dialog");
    drawer.setAttribute("aria-modal", "true");
    drawer.setAttribute("aria-label", "Shopping Cart and Order Calculator");
    drawer.hidden = true;

    document.body.appendChild(backdrop);
    document.body.appendChild(drawer);
  }

  function openDrawer(){
    ensureDrawer();
    renderDrawer();
    var bd = document.getElementById("rr-cart-backdrop");
    var dr = document.getElementById("rr-cart-drawer");
    if (bd) bd.hidden = false;
    if (dr) {
      dr.hidden = false;
      dr.classList.add("is-open");
      var closeBtn = dr.querySelector("[data-rr-cart-close]");
      if (closeBtn) closeBtn.focus();
    }
    document.documentElement.classList.add("rr-drawer-open");
  }

  function closeDrawer(){
    var bd = document.getElementById("rr-cart-backdrop");
    var dr = document.getElementById("rr-cart-drawer");
    if (bd) bd.hidden = true;
    if (dr) {
      dr.classList.remove("is-open");
      dr.hidden = true;
    }
    document.documentElement.classList.remove("rr-drawer-open");
  }

  function renderDrawer(){
    ensureDrawer();
    var dr = document.getElementById("rr-cart-drawer");
    if (!dr) return;
    var calc = computeOrder(cart, prefs.dest, prefs.tier, prefs.currency);

    var itemsHtml = "";
    if (calc.empty) {
      itemsHtml =
        '<div class="rr-cart-empty">' +
          '<p><strong>Your cart is empty.</strong></p>' +
          '<p>Add items from the Official Switch 2 Reseller Shop or Retro Nintendo Shop to calculate live Mail, Parcel, and Express shipping, VAT, and delivery windows.</p>' +
          '<div class="rr-cart-empty-links">' +
            '<a class="btn" href="' + esc(ROOT + "/shop/reseller/") + '">Switch 2 Reseller Shop &rarr;</a>' +
            '<a class="btn ghost" href="' + esc(ROOT + "/shop/retro/") + '">Retro Nintendo Shop &rarr;</a>' +
          '</div>' +
        '</div>';
    } else {
      itemsHtml = '<ul class="rr-cart-list">' + cart.map(function(it){
        var unit = fromUsd(itemUnitUsd(it.base_price_usd), prefs.currency);
        var line = r2(unit * it.qty);
        return (
          '<li class="rr-cart-item">' +
            '<img src="' + esc(it.image) + '" alt="" width="64" height="40" loading="lazy">' +
            '<div class="rr-cart-item-info">' +
              '<strong>' + esc(it.name) + '</strong>' +
              '<span class="rr-cart-item-meta">' + esc(it.vendor_mor) + ' · Dispatches ' + it.dispatch_days_min + '–' + it.dispatch_days_max + 'd</span>' +
              '<div class="rr-cart-item-row">' +
                '<div class="rr-qty">' +
                  '<button type="button" data-rr-qty-dec="' + esc(it.id) + '" aria-label="Decrease quantity">&minus;</button>' +
                  '<span>' + it.qty + '</span>' +
                  '<button type="button" data-rr-qty-inc="' + esc(it.id) + '" aria-label="Increase quantity">+</button>' +
                '</div>' +
                '<strong class="rr-cart-line-price">' + esc(fmtMoney(line, prefs.currency)) + '</strong>' +
                '<button type="button" class="rr-cart-rm" data-rr-rm="' + esc(it.id) + '" aria-label="Remove item">&times;</button>' +
              '</div>' +
            '</div>' +
          '</li>'
        );
      }).join("") + '</ul>';
    }

    var checkoutGateHtml = !PAYMENT_SYSTEM_LIVE
      ? '<div class="rr-pay-gate" role="status">' +
          '<strong>Checkout Opening Soon</strong>' +
          '<p>Payment system is being finalized. Your cart and full total estimate are saved locally; orders are not accepted until payment goes live.</p>' +
        '</div>' +
        '<button type="button" class="btn rr-checkout-btn" data-rr-checkout disabled aria-disabled="true">Checkout Opening Soon (Payment Offline)</button>'
      : '<button type="button" class="btn rr-checkout-btn" data-rr-checkout>Proceed to Partner Checkout &rarr;</button>';

    dr.innerHTML =
      '<div class="rr-cart-head">' +
        '<div><h2>Your Cart (' + calc.itemCount + ')</h2><span class="rr-cart-sub">Direct Merchant-of-Record Fulfillment</span></div>' +
        '<button type="button" class="rr-cart-close" data-rr-cart-close aria-label="Close cart">&times;</button>' +
      '</div>' +
      '<div class="rr-cart-curbar">' +
        '<span>Currency:</span>' +
        '<div class="rr-cur-group">' + renderCurrencyPills(prefs.currency) + '</div>' +
        (calc.itemCount > 0 ? '<button type="button" class="rr-cart-clear" data-rr-clear>Clear</button>' : '') +
      '</div>' +
      '<div class="rr-cart-body">' +
        itemsHtml +
        '<div class="rr-cart-calc">' +
          '<label class="rr-field"><span>Destination</span>' +
            '<select data-rr-dest aria-label="Cart shipping destination">' + renderDestOptions(prefs.dest) + '</select>' +
          '</label>' +
          '<div class="rr-field"><span>Shipping Option</span>' +
            '<div class="rr-tier-grid">' + renderTierButtons(prefs.dest, prefs.tier, calc.totalKg, prefs.currency) + '</div>' +
          '</div>' +
          '<label class="rr-field"><span>Optional c/o Recipient</span>' +
            '<input type="text" data-rr-co placeholder="e.g. c/o Alex Rivera" value="' + esc(prefs.co) + '" maxlength="80">' +
            '<small class="rr-co-note">' + esc(calc.dest.co_note) + (prefs.co ? ' · Preview: <strong>c/o ' + esc(prefs.co) + '</strong>' : '') + '</small>' +
          '</label>' +
          '<dl class="rr-totals">' +
            '<div><dt>Items Subtotal</dt><dd>' + esc(fmtMoney(calc.subtotal, prefs.currency)) + '</dd></div>' +
            '<div><dt>Shipping (' + esc(calc.tier.label) + ')</dt><dd>' + esc(fmtMoney(calc.shipping, prefs.currency)) + '</dd></div>' +
            '<div><dt>Handling Fee (Flat €5.00)</dt><dd>' + esc(fmtMoney(calc.handling, prefs.currency)) + '</dd></div>' +
            '<div><dt>' + esc(calc.vatLabel) + '</dt><dd>' + esc(fmtMoney(calc.vat, prefs.currency)) + '</dd></div>' +
            '<div class="rr-grand"><dt>Estimated Total</dt><dd>' + esc(fmtMoney(calc.grandTotal, prefs.currency)) + '</dd></div>' +
          '</dl>' +
          '<div class="rr-eta-box">' +
            '<strong>Est. Delivery: ' + calc.etaMin + '–' + calc.etaMax + ' business days</strong>' +
            '<span>Dispatches in ' + calc.dispatchMin + '–' + calc.dispatchMax + ' business days from licensed MoR warehouse · ' + esc(calc.tier.courier) + (calc.totalKg > 0 ? ' · ' + calc.totalKg.toFixed(2) + ' kg' : '') + '</span>' +
          '</div>' +
          checkoutGateHtml +
        '</div>' +
      '</div>';
  }

  function injectHeaderCartButton(){
    if (document.querySelector("[data-rr-cart-open]")) return;
    var tools = document.querySelector(".top .tools") || document.querySelector(".top .top-actions");
    if (!tools) return;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "ibtn rr-cart-trigger";
    btn.setAttribute("data-rr-cart-open", "");
    btn.setAttribute("aria-label", "Open shopping cart");
    btn.innerHTML = '<span aria-hidden="true">🛒</span><span class="rr-cart-badge" data-rr-cart-count>0</span>';
    tools.insertBefore(btn, tools.firstChild);
  }

  function updateBadges(){
    var count = cart.reduce(function(acc, x){ return acc + (parseInt(x.qty, 10) || 0); }, 0);
    document.querySelectorAll("[data-rr-cart-count]").forEach(function(el){
      el.textContent = String(count);
      el.classList.toggle("has-items", count > 0);
    });
  }

  function syncUI(){
    updateBadges();
    updateVisiblePrices();
    renderInlineCalculator();
    var dr = document.getElementById("rr-cart-drawer");
    if (dr && !dr.hidden) renderDrawer();
  }

  function indexCatalog(data, shopId){
    if (!data || !Array.isArray(data.items)) return;
    data.items.forEach(function(it){
      if (it && it.id && it.stock_status === "in_stock") {
        catalogIndex[it.id] = Object.assign({ shop: shopId }, it);
      }
    });
  }

  document.addEventListener("click", function(e){
    var t = e.target;
    if (!t || !t.closest) return;

    var openBtn = t.closest("[data-rr-cart-open]");
    if (openBtn) { e.preventDefault(); openDrawer(); return; }

    var closeBtn = t.closest("[data-rr-cart-close]");
    if (closeBtn) { e.preventDefault(); closeDrawer(); return; }

    var addBtn = t.closest("[data-rr-add-cart]");
    if (addBtn) {
      e.preventDefault();
      var id = addBtn.getAttribute("data-rr-add-cart");
      var item = catalogIndex[id];
      if (!item) {
        item = {
          id: id,
          name: addBtn.getAttribute("data-rr-name") || "Nintendo Item",
          shop: addBtn.getAttribute("data-rr-shop") || "reseller",
          base_price_usd: Number(addBtn.getAttribute("data-rr-base")) || 29.99,
          weight_kg: Number(addBtn.getAttribute("data-rr-weight")) || 0.35,
          vendor_mor: addBtn.getAttribute("data-rr-vendor") || "Official Partner (MoR)",
          dispatch_days_min: Number(addBtn.getAttribute("data-rr-dmin")) || 2,
          dispatch_days_max: Number(addBtn.getAttribute("data-rr-dmax")) || 4,
          image: addBtn.getAttribute("data-rr-img") || (ROOT + "/media/cards/home.jpg"),
          stock_status: "in_stock"
        };
      }
      addItem(item);
      return;
    }

    var inc = t.closest("[data-rr-qty-inc]");
    if (inc) { updateQty(inc.getAttribute("data-rr-qty-inc"), 1); return; }

    var dec = t.closest("[data-rr-qty-dec]");
    if (dec) { updateQty(dec.getAttribute("data-rr-qty-dec"), -1); return; }

    var rm = t.closest("[data-rr-rm]");
    if (rm) { removeItem(rm.getAttribute("data-rr-rm")); return; }

    if (t.closest("[data-rr-clear]")) { clearCart(); return; }

    var curBtn = t.closest("[data-rr-cur]");
    if (curBtn) {
      prefs.currency = curBtn.getAttribute("data-rr-cur");
      savePrefs(prefs);
      syncUI();
      return;
    }

    var tierBtn = t.closest("[data-rr-tier]");
    if (tierBtn) {
      prefs.tier = tierBtn.getAttribute("data-rr-tier");
      savePrefs(prefs);
      syncUI();
      return;
    }

    var chk = t.closest("[data-rr-checkout]");
    if (chk) {
      if (!PAYMENT_SYSTEM_LIVE) {
        e.preventDefault();
        e.stopPropagation();
        return false;
      }
    }
  });

  document.addEventListener("change", function(e){
    var t = e.target;
    if (t && t.matches && t.matches("[data-rr-dest]")) {
      prefs.dest = t.value;
      savePrefs(prefs);
      syncUI();
    }
  });

  document.addEventListener("input", function(e){
    var t = e.target;
    if (t && t.matches && t.matches("[data-rr-co]")) {
      prefs.co = t.value.slice(0, 80);
      savePrefs(prefs);
      document.querySelectorAll("[data-rr-co]").forEach(function(inp){
        if (inp !== t) inp.value = prefs.co;
      });
      var d = rates.destinations[prefs.dest] || rates.destinations.NO;
      document.querySelectorAll(".rr-co-note").forEach(function(n){
        n.innerHTML = esc(d.co_note) + (prefs.co ? ' · Preview: <strong>c/o ' + esc(prefs.co) + '</strong>' : '');
      });
    }
  });

  document.addEventListener("keydown", function(e){
    if (e.key === "Escape") closeDrawer();
  });

  function boot(){
    injectHeaderCartButton();
    ensureDrawer();
    syncUI();

    if (typeof fetch === "function") {
      fetch(ROOT + "/data/shipping-rates.json", { credentials: "same-origin" })
        .then(function(r){ return r.ok ? r.json() : null; })
        .then(function(d){ if (d && d.destinations) { rates = d; syncUI(); } })
        .catch(function(){});
      fetch(ROOT + "/data/shop-reseller.json", { credentials: "same-origin" })
        .then(function(r){ return r.ok ? r.json() : null; })
        .then(function(d){ indexCatalog(d, "reseller"); })
        .catch(function(){});
      fetch(ROOT + "/data/shop-retro.json", { credentials: "same-origin" })
        .then(function(r){ return r.ok ? r.json() : null; })
        .then(function(d){ indexCatalog(d, "retro"); })
        .catch(function(){});
    }
  }

  window.RRShop = {
    PAYMENT_SYSTEM_LIVE: PAYMENT_SYSTEM_LIVE,
    itemUnitUsd: itemUnitUsd,
    shippingUsd: shippingUsd,
    computeOrder: computeOrder,
    addItem: addItem,
    clearCart: clearCart,
    openDrawer: openDrawer,
    closeDrawer: closeDrawer,
    getCart: function(){ return cart.slice(); },
    getPrefs: function(){ return Object.assign({}, prefs); }
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
