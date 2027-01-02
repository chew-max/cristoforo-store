const fs = require("node:fs");
const assert = require("node:assert/strict");
const path = require("node:path");
const { parseMetaCheckout } = require("../assets/js/meta-checkout.js");

const html = fs.readFileSync("_site/checkout/meta/index.html", "utf8");
const match = html.match(/<script id="meta-checkout-data" type="application\/json">([\s\S]*?)<\/script>/);
assert.ok(match, "Checkout metadata is missing from the built page");
const data = JSON.parse(match[1]);
const catalog = JSON.parse(fs.readFileSync("_data/commerce-catalog.json", "utf8"));
const expected = new Map();
for (const product of Object.values(catalog)) {
  for (const variant of Object.values(product.variant_index)) {
    if (variant.available === true) expected.set(variant.sku, { product, variant });
  }
}
const actual = new Map();
for (const product of data.products) {
  for (const variant of product.variants) {
    assert.ok(!actual.has(variant.sku), "Duplicate checkout SKU");
    actual.set(variant.sku, { product, variant });
  }
}
assert.equal(actual.size, expected.size);
const base = data.checkoutUrl.replace(/\/checkout\/$/, "");
const localPath = (url, suffix = "") => {
  assert.ok(url.startsWith(base + "/"));
  return path.join("_site", url.slice(base.length + 1), suffix);
};
assert.ok(fs.existsSync(localPath(data.checkoutUrl, "index.html")));
for (const [sku, want] of expected) {
  const got = actual.get(sku);
  assert.ok(got, "Missing checkout SKU " + sku);
  assert.equal(got.product.productId, want.product.product_id);
  assert.equal(got.variant.price_cents, want.variant.price_cents);
  assert.equal(got.variant.price, want.variant.price);
  assert.deepEqual(got.variant.options, want.variant.options);
  assert.ok(fs.existsSync(localPath(got.product.url, "index.html")), "Missing product route");
  assert.ok(fs.existsSync(localPath(got.product.image)), "Missing product image");
}
const ids = [...expected.keys()];
const sample = parseMetaCheckout("?products=" + encodeURIComponent(ids[0] + ":2," + ids[ids.length - 1] + ":1"), data);
assert.deepEqual(sample.cart.map(r => [r.sku, r.quantity]), [[ids[0], 2], [ids[ids.length - 1], 1]]);
console.log("Built checkout handoff validated against " + actual.size + " available variants.");
