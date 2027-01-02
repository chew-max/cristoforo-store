/* Meta sends products=SKU:quantity,SKU:quantity and optional coupon. */
(function () {
  "use strict";

  const CART_KEY = "jekyllCommerceCart";
  const PENDING_KEY = "jekyllCommercePendingOrder";
  const TRACKING_KEYS = ["cart_origin", "fbclid", "utm_source", "utm_medium",
    "utm_campaign", "utm_content", "utm_term", "utm_id"];

  function parseMetaCheckout(search, data) {
    const params = new URLSearchParams(search);
    const productValues = params.getAll("products");
    const couponValues = params.getAll("coupon");
    if (productValues.length !== 1 || !productValues[0] ||
        productValues[0].length > 12000 || couponValues.length > 1 ||
        (couponValues[0] || "").length > 128) {
      throw new Error("This shopping bag link is incomplete or invalid. Please return to the social shop and try again.");
    }
    const limit = Number(data.maxQuantity);
    if (!Number.isSafeInteger(limit) || limit < 1) throw new Error("Checkout is temporarily unavailable.");
    const lookup = new Map();
    for (const product of data.products) {
      for (const variant of product.variants) {
        if (lookup.has(variant.sku)) throw new Error("Checkout is temporarily unavailable.");
        lookup.set(variant.sku, { product, variant });
      }
    }
    const quantities = new Map();
    for (const entry of productValues[0].split(",")) {
      const match = /^([A-Za-z0-9_.-]{1,100}):([1-9][0-9]*)$/.exec(entry);
      if (!match) throw new Error("The shopping bag contains an invalid product or quantity.");
      const [, sku, quantity] = match;
      const total = (quantities.get(sku) || 0) + Number(quantity);
      if (!Number.isSafeInteger(total) || total > limit) {
        throw new Error("A product exceeds our maximum quantity of " + limit + ". Please update your social shopping bag.");
      }
      if (!lookup.has(sku)) throw new Error("One or more products are no longer available. Please update your social shopping bag.");
      quantities.set(sku, total);
    }
    const cart = Array.from(quantities, ([sku, quantity]) => {
      const { product, variant } = lookup.get(sku);
      if (!Number.isSafeInteger(variant.price_cents) || variant.price_cents <= 0 ||
          Number(variant.price) !== variant.price_cents / 100) {
        throw new Error("A product price could not be verified. Please try again later.");
      }
      return {
        productId: product.productId, sku, title: product.title,
        price: variant.price_cents / 100, url: product.url, image: product.image,
        options: { ...variant.options }, color: variant.options.color || null,
        size: variant.options.size || null, quantity
      };
    });
    // Preserve attribution on the checkout URL; never forward product or coupon
    // query values as prices, customer details, or payment authorization.
    const tracking = new URLSearchParams();
    for (const key of TRACKING_KEYS) {
      const value = params.get(key);
      if (value && value.length <= 512) tracking.set(key, value);
    }
    return { cart, couponPresent: Boolean(couponValues[0]), tracking };
  }

  function sameCart(a, b) {
    if (!Array.isArray(a) || a.length !== b.length) return false;
    const quantities = new Map(a.map(item => [item.sku, item.quantity]));
    return quantities.size === a.length && b.every(item => quantities.get(item.sku) === item.quantity);
  }

  function start(doc, win) {
    const status = doc.getElementById("meta-checkout-status");
    const confirm = doc.getElementById("meta-checkout-confirm");
    const coupon = doc.getElementById("meta-checkout-coupon");
    try {
      const data = JSON.parse(doc.getElementById("meta-checkout-data").textContent);
      const handoff = parseMetaCheckout(win.location.search, data);
      const target = new URL(data.checkoutUrl, win.location.origin);
      if (target.origin !== win.location.origin) throw new Error("Invalid checkout destination.");
      for (const [key, value] of handoff.tracking) target.searchParams.set(key, value);
      const pending = win.sessionStorage.getItem(PENDING_KEY);
      if (pending && pending !== "null") {
        throw new Error("You have an unfinished payment. View your existing shopping bag and resolve your payment before starting another order.");
      }
      const previous = JSON.parse(win.localStorage.getItem(CART_KEY) || "[]");
      if (!Array.isArray(previous)) throw new Error("Your existing shopping bag could not be read. Please review it before continuing.");
      const existingDifferent = previous.length > 0 && !sameCart(previous, handoff.cart);
      function proceed() {
        try {
          // Replace only after validating every item and, when necessary,
          // receiving explicit shopper confirmation. Reopening the link is idempotent.
          const latest = JSON.parse(win.localStorage.getItem(CART_KEY) || "[]");
          if (!sameCart(latest, previous) && !(Array.isArray(latest) && !latest.length && !previous.length)) {
            throw new Error("Your shopping bag changed while you were here. Please reopen the social shopping bag link.");
          }
          const pendingNow = win.sessionStorage.getItem(PENDING_KEY);
          if (pendingNow && pendingNow !== "null") throw new Error("Please resolve your unfinished payment first.");
          win.localStorage.setItem(CART_KEY, JSON.stringify(handoff.cart));
          win.location.replace(target.href);
        } catch (error) {
          status.textContent = error.message;
          confirm.hidden = true;
        }
      }
      if (handoff.couponPresent) {
        coupon.textContent = "Social shop coupon codes are not currently supported. No discount has been applied. Review the full price before continuing.";
        coupon.hidden = false;
      }
      if (existingDifferent || handoff.couponPresent) {
        status.textContent = existingDifferent
          ? "You already have items in your website shopping bag. Continuing will replace them with the items from your social shop."
          : "Your social shopping bag is ready. Please review the coupon notice before continuing.";
        confirm.textContent = existingDifferent ? "Replace bag and continue" : "Continue without coupon";
        confirm.hidden = false;
        confirm.addEventListener("click", proceed, { once: true });
      } else {
        proceed();
      }
    } catch (error) {
      status.textContent = error.message || "Unable to transfer your shopping bag. Please try again.";
      confirm.hidden = true;
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { parseMetaCheckout, sameCart, start };
  } else {
    start(document, window);
  }
}());
