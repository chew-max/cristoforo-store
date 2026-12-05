---
layout: default
title: About
description: Learn more about our brand, products, and what inspires what we make.
---

<!-- ABOUT HERO -->
<section
  class="about-hero"
  style="--about-hero-image: url('{{ site.data.store.homepage.hero.image | relative_url }}');"
>
  <div class="page-width">
    <div class="about-hero__content">

      <p class="about-eyebrow">
        THE HOUSE OF S. CRISTOFORO
      </p>

      <h1>
        FAITH. STRENGTH. PURPOSE.
      </h1>

      <p class="about-hero__intro">
        S. Cristoforo is a contemporary fashion house where classical artistry, sacred heritage and modern streetwear converge. Rooted in symbolism and driven by purpose, each collection explores the relationship between identity, strength and human expression.
      </p>

    </div>
  </div>
</section>


<!-- WHERE IT STARTED -->
<section class="about-story">
  <div class="page-width">

    <div class="about-story__grid">

      <div class="about-story__content">

        <p class="about-eyebrow">
          THE STORY BEHIND THE HOUSE
        </p>

        <h2>
          More than what you wear. A reflection of what you carry.
        </h2>

        <p>
          House of Cristoforo was born from something deeply personal &mdash; the name of its founder, Christopher. Derived from the Greek meaning &ldquo;Bearer of Christ&rdquo; and inspired by the enduring legend of Saint Christopher, who carried Christ across a river, the name represents more than an identity. It embodies the virtues of faith, strength, service, and perseverance. It reflects the founder&rsquo;s faith, the moral convictions by which he strives to live, and the belief that every life carries a greater purpose.
        </p>

        <p>
          Rooted in faith, shaped by heritage, and driven by purpose, House of Cristoforo brings these convictions to life through the intersection of sacred symbolism, timeless artistry, and contemporary fashion.
        </p>

        <p>
          We believe that faith is more than something we profess. It is something we carry through our actions, our character, the challenges we overcome, and the legacy we leave behind.
        </p>

        <p>
          Every piece is designed as an expression of that belief &mdash; a reminder to stand firm in your convictions, walk with humility, live with intention, and never lose sight of what matters most.
        </p>

        <p>
          More than apparel, House of Cristoforo is an expression of identity, conviction, and the enduring pursuit of a life lived with purpose.
        </p>

        <p>
          <strong>Fede &middot; Forza &middot; Proposito.</strong>
        </p>

        <p>
          Faith. Strength. Purpose.
        </p>

        <a href="{{ '/shop/' | relative_url }}" class="button">
          Shop the Collection
        </a>

      </div>


      <div class="about-story__image">

        <img
          src="{{ site.data.store.homepage.promo.image | relative_url }}"
          alt="{{ site.data.store.brand.name }}"
          loading="lazy"
        >

      </div>

    </div>

  </div>
</section>


<!-- BRAND VALUES -->
<section class="about-values">
  <div class="page-width">

    <div class="about-section-heading">

      <p class="about-eyebrow">
        WHAT WE MAKE
      </p>

      <h2>
        Designed with Conviction.
      </h2>

      <p>
        Rooted in faith, shaped by heritage, and driven by purpose. House of Cristoforo creates apparel that represents the values we live by.
      </p>

      <p>
        Every piece is a reminder that strength is built through conviction, and true purpose is carried into everything we do.
      </p>

    </div>


    <div class="about-values__grid">

      <article class="about-value-card">

        <span class="about-value-card__number">
          01 &mdash; FEDE
        </span>

        <h3>Faith</h3>

        <p>
          Faith is our foundation. It is the conviction to trust in God, remain steadfast in uncertainty, and carry our beliefs through the way we live, act, and treat others.
        </p>

      </article>


      <article class="about-value-card">

        <span class="about-value-card__number">
          02 &mdash; FORZA
        </span>

        <h3>Strength</h3>

        <p>
          True strength is measured not by power, but by character. It is found in perseverance through adversity, humility in victory, and the courage to stand firm in our convictions.
        </p>

      </article>


      <article class="about-value-card">

        <span class="about-value-card__number">
          03 &mdash; PROPOSITO
        </span>

        <h3>Purpose</h3>

        <p>
          Every life carries meaning beyond itself. Purpose is the commitment to live intentionally, honor what we believe, and leave a legacy that reflects something greater than ourselves.
        </p>

      </article>

    </div>


    <div class="about-made-to-order">

      <h3>
        Made With Less Waste
      </h3>

      <p>
        Many of our products are made to order. This allows us to offer
        more designs and options without producing large amounts of
        unnecessary inventory.
      </p>

    </div>

  </div>
</section>


<!-- BRAND STATEMENT -->
<section class="about-cta">
  <div class="page-width">

    <div class="about-cta__inner">

      <p class="about-eyebrow">
        {{ site.data.store.brand.name | upcase }}
      </p>

      <h2>
        Carry What You Believe.<br>
        Live What You Stand For.
      </h2>

      <p>
        Our journey is only beginning. As House of Cristoforo evolves, we remain committed to creating collections that honor faith, embrace individuality, and celebrate the strength of conviction.
      </p>
	  <p> &nbsp; </p>
      <p>
        What you wear is an expression of who you are. What you carry within is a reflection of what you stand for. Wear your faith. Live with intention. Carry your purpose.
      </p>

      <div class="about-cta__actions">

        <a href="{{ '/shop/' | relative_url }}" class="button">
          Shop All Products
        </a>

        <a
          href="{{ '/contact/' | relative_url }}"
          class="about-text-link"
        >
          Contact Us &rarr;
        </a>

      </div>

    </div>

  </div>
</section>


<!-- COMPANY INFO -->
<section class="about-company">
  <div class="page-width">

    <p>
      Questions? Contact us at
      <a href="mailto:{{ site.data.store.contact.email }}">
        {{ site.data.store.contact.email }}
      </a>.
    </p>

  </div>
</section>
