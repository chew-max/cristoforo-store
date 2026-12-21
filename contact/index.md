---
layout: default
title: Contact
description: Get in touch with our customer support team.
---

<section class="contact-hero">
  <div class="page-width">

    <div class="contact-hero__content">

      <p class="contact-eyebrow">
        GET IN TOUCH
      </p>

      <h1>
        Questions?<br>
        We're here.
      </h1>

      <p class="contact-hero__text">
        Have a question about an order, product, shipping,
        or anything else? We'd be happy to help.
      </p>

    </div>

  </div>
</section>


<section class="contact-main">
  <div class="page-width">

    <div class="contact-grid">

      <div class="contact-info">

        <p class="contact-eyebrow">
          HOW CAN WE HELP?
        </p>

        <h2>
          Customer support without the runaround.
        </h2>

        <p>
          Whether you're checking on an order or just have a
          question before buying, send us a message and we'll
          point you in the right direction.
        </p>

        <ul class="contact-reasons">
          <li>Existing orders</li>
          <li>Product questions</li>
          <li>Shipping questions</li>
          <li>Returns & refunds</li>
          <li>General questions</li>
        </ul>

      </div>


      <div class="contact-card">

        <p class="contact-card__label">
          CUSTOMER SUPPORT
        </p>

        <h3>Email us</h3>

        <a
          href="mailto:{{ site.data.store.contact.email }}"
          class="contact-card__email"
        >
          {{ site.data.store.contact.email }}
        </a>

        <p>
          Send us an email and we'll get back to you
          as soon as possible.
        </p>

        <a
          href="mailto:{{ site.data.store.contact.email }}"
          class="button contact-card__button"
        >
          SEND AN EMAIL
        </a>

      </div>

    </div>

  </div>
</section>


<section class="contact-faq" aria-labelledby="contact-faq-title">
  <div class="page-width">
    <div class="contact-faq__inner">
      <p class="contact-eyebrow">FROM OUR HOUSE TO YOURS</p>
      <h2 id="contact-faq-title">Frequently Asked Questions</h2>
      <p class="contact-faq__intro">Everything you need to know about your order.</p>
      <details class="contact-faq__item" name="cristoforo-faq">
        <summary>Are Your Clothes Unisex?</summary>
        <div class="contact-faq__answer">
          <p>Many of our pieces are designed to be worn regardless of gender. Fit and sizing vary by garment, so we recommend reviewing the individual product descriptions and sizing guides before ordering.</p>
        </div>
      </details>
      <details class="contact-faq__item" name="cristoforo-faq">
        <summary>Where are your products made &amp; shipped from?</summary>
        <div class="contact-faq__answer">
          <p>We work with production and fulfillment partners to bring our designs to life. Products may be produced and shipped from domestic or international facilities, depending on the garment and availability.</p><p>We currently deliver exclusively to addresses within the United States.</p>
        </div>
      </details>
      <details class="contact-faq__item" name="cristoforo-faq">
        <summary>How long does production and shipping take?</summary>
        <div class="contact-faq__answer">
          <p>Most orders require approximately 1-5 business days for processing and production.</p><p><strong>Standard U.S. orders:</strong> 5-12 business days.<br><strong>Specialty or internationally fulfilled products:</strong> 10-20 business days.</p><p>These estimates include production and shipping and are not guaranteed. Free standard U.S. shipping is available on merchandise subtotals over &#36;50, after applicable discounts and before taxes and shipping charges.</p><p><a href="{{ '/policies/shipping/' | relative_url }}">View Shipping Policy</a></p>
        </div>
      </details>
      <details class="contact-faq__item" name="cristoforo-faq">
        <summary>Do you keep products in stock?</summary>
        <div class="contact-faq__answer">
          <p>Many House of Cristoforo pieces are made to order, meaning production begins after your purchase is confirmed.</p><p>This approach helps limit unnecessary overproduction and excess inventory while allowing us to offer a distinctive collection of wearable art.</p>
        </div>
      </details>
      <details class="contact-faq__item" name="cristoforo-faq">
        <summary>Can I cancel my order?</summary>
        <div class="contact-faq__answer">
          <p>Please contact us as soon as possible if you wish to cancel or modify your order. Because products may enter production shortly after purchase, cancellations and modifications cannot be guaranteed.</p><p>Orders canceled before production begins may be eligible for a refund.</p>
        </div>
      </details>
      <details class="contact-faq__item" name="cristoforo-faq">
        <summary>What is your return policy?</summary>
        <div class="contact-faq__answer">
          <p>Because many of our pieces are made to order, we generally do not accept returns or exchanges for correctly produced items due to changes of mind, incorrect size or color selections, or personal preferences.</p><p>If your order arrives damaged, defective, misprinted, or incorrect, please contact us within 30 calendar days of delivery. Include your order number, a description of the issue, and photographs when applicable.</p><p>This policy does not limit your rights under applicable consumer protection laws.</p><p><a href="{{ '/policies/returns/' | relative_url }}">View Returns &amp; Refunds Policy</a></p>
        </div>
      </details>
      <details class="contact-faq__item" name="cristoforo-faq">
        <summary>Are your products eco-friendly?</summary>
        <div class="contact-faq__answer">
          <p>Our made-to-order approach helps reduce unnecessary overproduction and excess inventory.</p><p>Materials and manufacturing processes vary across our collection. While we recognize the importance of responsible production, we do not claim that every product is environmentally sustainable.</p>
        </div>
      </details>
    </div>
  </div>
</section>

<section class="contact-links">
  <div class="page-width">

    <div class="contact-links__header">
      <p class="contact-eyebrow">MORE INFORMATION</p>
      <h2>Looking for something else?</h2>
    </div>

    <div class="contact-links__grid">

      <a href="{{ '/policies/shipping/' | relative_url }}" class="contact-link-card">
        <span>01</span>
        <h3>Shipping</h3>
        <p>Learn about shipping and delivery.</p>
      </a>

      <a href="{{ '/policies/returns/' | relative_url }}" class="contact-link-card">
        <span>02</span>
        <h3>Returns & Refunds</h3>
        <p>Review our return and refund policy.</p>
      </a>

      <a href="{{ '/shop/' | relative_url }}" class="contact-link-card">
        <span>03</span>
        <h3>Shop</h3>
        <p>Browse the latest {{ site.data.store.brand.name }} products.</p>
      </a>

    </div>

  </div>
</section>