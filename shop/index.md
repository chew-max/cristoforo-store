---
layout: default
title: Shop
---

<section class="shop-page">

  <div class="page-width">

    <header class="shop-page__header">

      <p class="shop-page__eyebrow">
        Shop
      </p>

      {% assign best_sellers = site.data.store.collections | where: 'handle', 'best-sellers' | first %}
      <h1>{{ best_sellers.title }}</h1>

      <p>
        {{ best_sellers.description }}
      </p>

    </header>


    {% include shop-collections.html active="best-sellers" %}


    <div class="product-grid">

      {% assign best_seller_products = site.products | where_exp: 'product', 'product.collections contains best_sellers.handle' %}
      {% for product in best_seller_products %}

        {% include product-card.html product=product %}

      {% endfor %}

    </div>

  </div>

</section>
