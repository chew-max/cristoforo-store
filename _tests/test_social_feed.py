import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_scripts"))
from social_feed import META_FIELDS, normalize, write_meta


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name)
        self.site = self.source / "_site"
        (self.source / "_data").mkdir()
        (self.source / "_products").mkdir()
        (self.site / "assets/images").mkdir(parents=True)
        (self.site / "products/demo").mkdir(parents=True)
        (self.site / "products/demo/index.html").write_text("fixture")
        Image.new("RGB", (600, 800), "black").save(self.site / "assets/images/demo.webp")
        Image.new("RGB", (300, 400), "white").save(self.site / "assets/images/white.webp")
        (self.source / "_config.yml").write_text(yaml.safe_dump({
            "url": "https://example.com", "baseurl": "",
            "collections": {"products": {"permalink": "/products/:name/"}},
        }))
        (self.source / "_data/store.yml").write_text(yaml.safe_dump({
            "store": {"currency": "USD"}, "brand": {"name": "Demo"},
        }))
        self.product = {
            "product_id": "P1", "slug": "demo", "title": 'A "quoted", tee',
            "description": "**Details**\n- Café apparel", "collections": ["shirts"],
            "images": ["/assets/images/demo.webp", "/assets/images/white.webp"],
            "feed_color_images": {"White": "/assets/images/white.webp"},
        }
        self.catalog = {"P1": {
            "product_id": "P1", "price": 24.99, "price_cents": 2499,
            "option_names": ["color", "size"],
            "option_values": {"color": ["Black", "White"], "size": ["M", "L"]},
            "variant_index": {
                "Black||M": {"sku": "P1-B-M", "price": 24.99, "price_cents": 2499,
                             "options": {"color": "Black", "size": "M"}, "available": True,
                             "supplier_cost": 12},
                "White||M": {"sku": "P1-W-M", "price": 24.99, "price_cents": 2499,
                             "options": {"color": "White", "size": "M"}, "available": True},
                "Black||L": {"sku": "P1-B-L", "price": 24.99, "price_cents": 2499,
                             "options": {"color": "Black", "size": "L"}, "available": False},
            },
        }}

    def run_feed(self):
        (self.source / "_products/demo.md").write_text("---\n" + yaml.safe_dump(self.product) + "---\n")
        (self.source / "_data/commerce-catalog.json").write_text(json.dumps(self.catalog))
        return normalize(self.source, self.site)

    def test_csv_round_trip_and_allowlist(self):
        rows, excluded, shared = self.run_feed()
        self.assertEqual([r["id"] for r in rows], ["P1-B-M", "P1-W-M"])
        self.assertEqual(excluded, 1)
        self.assertEqual(shared, ["P1"])
        self.assertEqual(rows[0]["price"], "24.99 USD")
        self.assertEqual(rows[0]["description"], "Details Café apparel")
        self.assertEqual(rows[0]["link"], "https://example.com/products/demo/")
        self.assertEqual(set(rows[0]), set(META_FIELDS))
        self.assertNotEqual(rows[0]["image_link"], rows[1]["image_link"])
        for row in rows:
            path = self.site / row["image_link"].split("https://example.com/")[1]
            with Image.open(path) as im:
                self.assertEqual(im.format, "JPEG")
                self.assertGreaterEqual(min(im.size), 500)
        dest = self.site / "feeds/meta-products.csv"
        write_meta(rows, dest)
        with dest.open(newline="", encoding="utf-8") as f:
            self.assertEqual(list(csv.DictReader(f)), rows)
        self.assertNotIn("supplier_cost", dest.read_text())

    def test_duplicate_sku(self):
        self.catalog["P1"]["variant_index"]["White||M"]["sku"] = "P1-B-M"
        with self.assertRaisesRegex(ValueError, "duplicate SKU"):
            self.run_feed()

    def test_invalid_price(self):
        self.catalog["P1"]["variant_index"]["Black||M"]["price"] = 20
        with self.assertRaisesRegex(ValueError, "price and price_cents disagree"):
            self.run_feed()

    def test_landing_page_price(self):
        variant = self.catalog["P1"]["variant_index"]["Black||M"]
        variant.update(price=20, price_cents=2000)
        with self.assertRaisesRegex(ValueError, "differs from its landing page"):
            self.run_feed()

    def test_missing_page(self):
        (self.site / "products/demo/index.html").unlink()
        with self.assertRaisesRegex(ValueError, "Built page missing"):
            self.run_feed()

    def test_missing_image(self):
        (self.site / "assets/images/demo.webp").unlink()
        with self.assertRaisesRegex(ValueError, "Built image missing"):
            self.run_feed()

    def test_empty_feed(self):
        for v in self.catalog["P1"]["variant_index"].values():
            v["available"] = False
        with self.assertRaisesRegex(ValueError, "empty feed"):
            self.run_feed()

    def test_strict_availability(self):
        self.catalog["P1"]["variant_index"]["Black||M"]["available"] = "true"
        with self.assertRaisesRegex(ValueError, "availability must be boolean"):
            self.run_feed()


if __name__ == "__main__":
    unittest.main()
