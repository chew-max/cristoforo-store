"""Generate a public retail feed after Jekyll has built the storefront."""
import argparse
import csv
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote, urlsplit

import yaml
from PIL import Image, ImageOps


META_FIELDS = (
    "id", "title", "description", "availability", "condition", "price",
    "link", "image_link", "brand", "item_group_id", "color", "size",
    "material", "google_product_category", "additional_image_link",
)
# The existing storefront gallery has no explicit variant-image mappings.
# These optional front matter fields let merchants supply verified mappings later:
# feed_color_images: { Black: /assets/images/... }
# feed_color: Black / White (for products with no selectable color)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_front_matter(path):
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    require(len(parts) == 3 and not parts[0].strip(), f"{path}: missing front matter")
    return yaml.safe_load(parts[1])


def plain_text(value):
    text = str(value or "")
    text = re.sub(r"(?m)^\s{0,3}(?:#{1,6}\s+|[-*+]\s+)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("**", "").replace("__", "").replace("*", "").replace("`", "")
    return " ".join(text.split())


def category(collections):
    tags = {str(x).lower() for x in collections}
    if "hats" in tags:
        return "Apparel & Accessories > Clothing Accessories > Hats"
    if "matching-sets" in tags:
        return "Apparel & Accessories > Clothing"
    if "pants" in tags:
        return "Apparel & Accessories > Clothing > Pants"
    if "hoodies" in tags:
        return "Apparel & Accessories > Clothing > Shirts & Tops"
    if "outerwear" in tags:
        return "Apparel & Accessories > Clothing > Outerwear"
    if "shirts" in tags:
        return "Apparel & Accessories > Clothing > Shirts & Tops"
    return "Apparel & Accessories > Clothing"


def public_url(origin, baseurl, relative):
    return origin + baseurl + quote(relative, safe="/-._~")


def asset_url(origin, baseurl, site, path, cache):
    if isinstance(path, str) and path in cache:
        return cache[path]
    require(isinstance(path, str) and path.startswith("/assets/images/"),
            f"Expected local image path, got {path!r}")
    require(not any(x in ("", ".", "..") for x in path[1:].split("/")),
            f"Invalid image path: {path}")
    require(Path(path).suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"},
            f"Unsupported image format: {path}")
    require((site / path.lstrip("/")).is_file(), f"Built image missing: {path}")
    # Meta documents JPEG, PNG and GIF. Keep website WebP files unchanged
    # and publish separate, content-addressed JPEG derivatives for social feeds.
    source_image = site / path.lstrip("/")
    digest = hashlib.sha256(source_image.read_bytes()).hexdigest()
    relative = f"/feeds/images/{digest}.jpg"
    destination = site / relative.lstrip("/")
    if not destination.exists():
        destination.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source_image) as original:
            image = ImageOps.exif_transpose(original).convert("RGBA")
            image.thumbnail((2048, 2048), Image.Resampling.LANCZOS)
            background = Image.new("RGB", (max(image.width, 500), max(image.height, 500)), "white")
            background.paste(image, ((background.width - image.width) // 2,
                                     (background.height - image.height) // 2), image)
            background.save(destination, format="JPEG", quality=90, optimize=True)
        require(destination.stat().st_size <= 8_000_000, f"Social image too large: {path}")
    cache[path] = public_url(origin, baseurl, relative)
    return cache[path]


def retail_price(variant, sku, currency):
    cents = variant.get("price_cents")
    require(type(cents) is int and cents > 0, f"{sku}: invalid retail cents")
    require(Decimal(str(variant.get("price"))) == Decimal(cents) / 100,
            f"{sku}: price and price_cents disagree")
    return f"{Decimal(cents) / 100:.2f} {currency}"


def normalize(source, site, base_path=None):
    config = yaml.safe_load((source / "_config.yml").read_text(encoding="utf-8"))
    store = yaml.safe_load((source / "_data/store.yml").read_text(encoding="utf-8"))
    origin = config["url"].rstrip("/")
    parts = urlsplit(origin)
    require(parts.scheme == "https" and parts.netloc and not parts.path and
            not parts.query and not parts.fragment and not parts.username,
            "Store URL must be a public HTTPS origin")
    baseurl = (config.get("baseurl", "") if base_path is None else base_path).rstrip("/")
    require(not baseurl or re.fullmatch(r"/[A-Za-z0-9._~/-]+", baseurl),
            "Invalid base path")
    currency = store["store"]["currency"]
    require(re.fullmatch(r"[A-Z]{3}", currency), "Invalid currency code")
    brand = store.get("social_commerce", {}).get("brand", store["brand"]["name"])
    require(isinstance(brand, str) and brand.strip(), "Missing brand")
    catalog = json.loads((source / "_data/commerce-catalog.json").read_text(encoding="utf-8"))
    rows, seen_skus, seen_products, routes = [], set(), set(), set()
    unavailable = 0
    image_cache = {}
    shared_color_products = []
    for path in sorted((source / "_products").glob("*.md")):
        product = read_front_matter(path)
        group = product["product_id"]
        require(group not in seen_products and group in catalog, f"{path}: duplicate or unknown product ID {group}")
        seen_products.add(group)
        entry = catalog[group]
        require(entry["product_id"] == group, f"{group}: catalog ID mismatch")
        variants = list(entry["variant_index"].values())
        require(variants, f"{group}: missing variants")
        for v in variants:
            sku = v.get("sku")
            require(isinstance(sku, str) and 0 < len(sku) <= 100 and sku == sku.strip()
                    and sku not in seen_skus, f"{group}: invalid or duplicate SKU {sku!r}")
            seen_skus.add(sku)
            require(type(v.get("available")) is bool, f"{sku}: availability must be boolean")
        available = [v for v in variants if v["available"]]
        unavailable += len(variants) - len(available)
        if not available:
            continue
        # This mirrors the configured products collection permalink. Fail if a
        # future page uses a different permalink or if Jekyll didn't render it.
        require(config["collections"]["products"]["permalink"] == "/products/:name/",
                "Update the generator for the changed collection permalink")
        slug = product.get("slug", path.stem)
        require(slug == path.stem and re.fullmatch(r"[a-z0-9-]+", slug)
                and not product.get("permalink"), f"{group}: unsupported product route")
        route = f"/products/{slug}/"
        require(route not in routes, f"Duplicate route {route}")
        routes.add(route)
        require((site / route.lstrip("/") / "index.html").is_file(), f"Built page missing: {route}")
        title = plain_text(product.get("title"))
        description = plain_text(product.get("description") or product.get("short_description"))
        require(0 < len(title) <= 150 and 0 < len(description) <= 5000,
                f"{group}: missing or oversized title/description")
        images = product.get("images") or []
        require(isinstance(images, list) and images, f"{group}: missing storefront gallery")
        # Validate even supplementary images, since the feed references them.
        image_urls = list(dict.fromkeys(asset_url(origin, baseurl, site, p, image_cache) for p in images))
        color_images = product.get("feed_color_images") or {}
        colors = {v["options"].get("color") for v in available}
        if len(colors) > 1 and not colors.issubset(color_images):
            shared_color_products.append(group)
        for v in available:
            sku = v["sku"]
            options = v["options"]
            require(set(options) == set(entry["option_names"]), f"{sku}: option keys mismatch")
            require(all(isinstance(value, str) and value.strip() and value in entry["option_values"][key]
                        for key, value in options.items()), f"{sku}: invalid option")
            price = retail_price(v, sku, currency)
            # Product links currently land on the parent page without variant
            # selection; never publish a variant price different from that page.
            require(v["price_cents"] == entry["price_cents"] and
                    Decimal(str(entry["price"])) == Decimal(v["price_cents"]) / 100,
                    f"{sku}: variant price differs from its landing page")
            color = options.get("color") or product.get("feed_color", "")
            primary = asset_url(origin, baseurl, site, color_images[color], image_cache) if color in color_images else image_urls[0]
            extra = [url for url in image_urls if url != primary][:10]
            rows.append({
                "id": sku, "title": title, "description": description,
                "availability": "in stock", "condition": "new", "price": price,
                "link": public_url(origin, baseurl, route), "image_link": primary,
                "brand": brand, "item_group_id": group, "color": color,
                "size": options.get("size", ""), "material": options.get("material", ""),
                "google_product_category": category(product.get("collections", [])),
                "additional_image_link": ",".join(extra),
            })
    require(seen_products == set(catalog), "Catalog and product pages do not match")
    require(rows, "Refusing to publish an empty feed")
    require(len(rows) + unavailable == len(seen_skus), "Variant reconciliation failed")
    return sorted(rows, key=lambda row: row["id"]), unavailable, shared_color_products


def write_meta(rows, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=META_FIELDS, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)
    with destination.open(encoding="utf-8", newline="") as output:
        require(list(csv.DictReader(output)) == rows, "CSV round-trip validation failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("."))
    parser.add_argument("--site", type=Path, default=Path("_site"))
    parser.add_argument("--base-path", default=None)
    args = parser.parse_args()
    rows, excluded, shared = normalize(args.source, args.site, args.base_path)
    write_meta(rows, args.site / "feeds/meta-products.csv")
    print(f"Meta feed: {len(rows)} available variants across {len({r['item_group_id'] for r in rows})} products; {excluded} unavailable variants omitted.")
    if shared:
        print("Review shared gallery image for multi-color products:", ", ".join(shared))


if __name__ == "__main__":
    main()
