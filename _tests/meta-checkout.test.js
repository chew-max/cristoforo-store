const test = require("node:test");
const assert = require("node:assert/strict");
const { parseMetaCheckout, sameCart, start } = require("../assets/js/meta-checkout.js");

const data = { maxQuantity: 10, checkoutUrl: "/checkout/", products: [{
  productId: "P1", title: "Tee", url: "/products/tee/", image: "/assets/images/tee.webp",
  variants: [
    { sku: "P1-B-M", price: 39.99, price_cents: 3999, options: { color: "Black", size: "M" } },
    { sku: "P1-W-L", price: 39.99, price_cents: 3999, options: { color: "White", size: "L" } }
  ]}, { productId: "P2", title: "Cap", url: "/products/cap/", image: "/assets/images/cap.webp",
  variants: [{ sku: "P2-B", price: 29.99, price_cents: 2999, options: { color: "Black", size: "One Size" } }]
}]};

function browser(search, previous = [], pending = null) {
  let stored = JSON.stringify(previous), redirected;
  const node = () => ({ textContent: "", hidden: true, addEventListener(_, fn) { this.click = fn; } });
  const elements = {
    "meta-checkout-data": { textContent: JSON.stringify(data) },
    "meta-checkout-status": node(), "meta-checkout-confirm": node(), "meta-checkout-coupon": node()
  };
  const doc = { getElementById: id => elements[id] };
  const win = {
    location: { search, origin: "https://example.com", replace: url => { redirected = url; } },
    localStorage: { getItem: () => stored, setItem: (_, value) => { stored = value; } },
    sessionStorage: { getItem: () => pending }
  };
  start(doc, win);
  return { elements, cart: () => JSON.parse(stored), redirect: () => redirected };
}

test("multi-product handoff including encoded delimiters and attribution", () => {
  const h = parseMetaCheckout("?products=P1-B-M%3A2%2CP2-B%3A1&fbclid=abc&utm_source=instagram&price=1", data);
  assert.deepEqual(h.cart.map(x => [x.productId, x.sku, x.quantity, x.price]), [
    ["P1","P1-B-M",2,39.99], ["P2","P2-B",1,29.99]
  ]);
  assert.equal(h.tracking.toString(), "fbclid=abc&utm_source=instagram");
  assert.equal(h.cart[0].options.size, "M");
});

test("duplicate rows combine quantities and repeat URLs do not add again", () => {
  const h = parseMetaCheckout("?products=P1-B-M:2,P1-B-M:3", data);
  assert.equal(h.cart[0].quantity, 5);
  assert.equal(sameCart(h.cart, parseMetaCheckout("?products=P1-B-M:5", data).cart), true);
  const b = browser("?products=P1-B-M:5", h.cart);
  assert.equal(b.cart()[0].quantity, 5);
  assert.equal(b.redirect(), "https://example.com/checkout/");
});

test("reject unknown, unavailable, malformed or excessive products atomically", () => {
  for (const query of ["", "?products=P1-B-M:0", "?products=P1-B-M:-1",
    "?products=P1-B-M:1.5", "?products=P1-B-M:11", "?products=P1-B-M:9,P1-B-M:2",
    "?products=P1-B-M:1,UNAVAILABLE:1", "?products=P1-B-M:1&products=P2-B:1",
    "?products=P1-B-M:1&coupon=A&coupon=B", "?products=P1-B-M:1,"]) {
    assert.throws(() => parseMetaCheckout(query, data));
  }
  const previous = [{ sku: "P2-B", quantity: 1 }];
  const b = browser("?products=P1-B-M:1,UNAVAILABLE:1", previous);
  assert.deepEqual(b.cart(), previous);
  assert.equal(b.redirect(), undefined);
});

test("empty basket redirects and saves exact cart", () => {
  const b = browser("?products=P1-W-L:2&cart_origin=instagram");
  assert.equal(b.redirect(), "https://example.com/checkout/?cart_origin=instagram");
  assert.equal(b.cart()[0].sku, "P1-W-L");
  assert.equal(b.cart()[0].quantity, 2);
});

test("different existing basket requires confirmation", () => {
  const previous = [{ sku: "P2-B", quantity: 1 }];
  const b = browser("?products=P1-B-M:1", previous);
  assert.deepEqual(b.cart(), previous);
  assert.equal(b.redirect(), undefined);
  const button = b.elements["meta-checkout-confirm"];
  assert.equal(button.hidden, false);
  button.click();
  assert.equal(b.cart()[0].sku, "P1-B-M");
  assert.equal(b.redirect(), "https://example.com/checkout/");
});

test("coupon is parsed and never silently claimed as applied", () => {
  const b = browser("?products=P1-B-M:1&coupon=SALE");
  assert.equal(b.elements["meta-checkout-coupon"].hidden, false);
  assert.match(b.elements["meta-checkout-coupon"].textContent, /No discount has been applied/);
  assert.equal(b.redirect(), undefined);
  b.elements["meta-checkout-confirm"].click();
  assert.equal(b.cart()[0].price, 39.99);
});

test("unfinished payment prevents changing the cart", () => {
  const previous = [{ sku: "P2-B", quantity: 1 }];
  const b = browser("?products=P1-B-M:1", previous, '{"orderReference":"pending"}');
  assert.deepEqual(b.cart(), previous);
  assert.equal(b.redirect(), undefined);
  assert.match(b.elements["meta-checkout-status"].textContent, /unfinished payment/);
});
