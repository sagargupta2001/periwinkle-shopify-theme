# Listing checklist

Read optional `material` from the current Register row. Include supplied wording
in a labelled description line and naturally in the title when useful. Preserve
blend/uncertainty details; never infer percentages, purity or allergy suitability.
If absent, add no material claim. The publication receipt includes the actual
Shopify `descriptionHtml` when material is supplied.

What a Shopify listing needs. The `/add-products` skill follows this list, so it's also
the place to change what the skill checks. Each line points to the decision behind it in
[decisions.md](../decisions.md).

- **Title:** describe the piece, for example "Teal Pattachitra Dupatta with Tree of
  Life". No supplier or marketplace brand names, no "(Copy)", no placeholders
  (decisions 9–11).
- **Description:** state only what's known from the client or the photo. If fabric,
  length or another detail is unknown, leave it out rather than guess (decision 17).
- **SEO:** leave the SEO title empty, since it falls back to the product title. Write
  a meta description of about 155 characters.
- **URL handle:** built from the final title.
- **Vendor:** Periwinkle By Sherry.
- **Product type:** Saree, Dupatta, Unstitched Salwar Suit, Miniature, Ceramics, Bag,
  or European earrings / necklace / ring.
- **Category** (Shopify's standard taxonomy): for dupattas, *Apparel & Accessories >
  Clothing Accessories > Traditional Clothing Accessories > Dupattas*.
- **Category metafields:** colour from the photo, using a plain existing colour name.
  Fabric only when the client states it. New clothing can't publish without a
  [fabric label](../../.claude/skills/add-products/references/shopify-listing.md#fabric-labels),
  so ask for the fabric if it's missing.
- **Collections:** add dupattas to *Periwinkle Dupattas*, sarees to *Periwinkle
  Sarees* and miniatures to *Periwinkle Miniatures* by hand, because those
  collections are manual (decision 5).
- **Tags:**
  - No `gift` tag or gift-collection membership for any category or price.
    Gifting is deferred to a separate future automation (decision 39).
  - Hashtags (`#pattachitra`, `#kanthastitch`…), only from those already in the store
    and only when the craft is clear.
  - Material tags for miniatures.
- **Variant:** one product, one variant. Use the single *Default Title* variant, with
  no options such as "Color" or "Fabric", because a one-value option shows a pointless
  picker on the product page. An accessory in several colours is the exception: see
  [accessories and colours](accessory-colours.md).
- **SKU, price, cost:** from the register's row, which includes any corrections. Cost goes
  in *Cost per item*. Search for the SKU in Shopify admin first, in both the `PBS-SAR-069` and
  `PBS/SAR/069` forms, because the register can't see SKUs on older products, and two pieces
  sharing one means the wrong piece can be packed.
- **Quantity:** usually 1.
- **Inventory:** keep *Track quantity* on and *Continue selling when out of stock* off
  (decision 16). Taxable off, like the rest of the store.
- **Shipping weight:** use the supplied category averages: Sarees 500 g,
  Salwar Kameez 750 g, Miniatures/Dupattas 250 g and Jewellery 100 g.
  An explicit per-item value overrides these defaults. Home Decor uses individual
  weights, with no category average; all five launch items are supplied, including
  HOM-001/005 at 1,000 g each. See the canonical [listing rules](../../.claude/skills/add-products/references/shopify-listing.md#price-inventory-and-media).
- **Photos:** use the client's own piece as the factual reference. Apparel gets
  a premium 4:5 Indian-model editorial hero; jewellery uses an Indian-model face
  close-up wearing the actual piece, then a product-only aesthetic tabletop photo.
  Objects use a styled product hero. All apparel images show the model
  wearing the finished product; supporting
  views use a distinct pose or drape that reveals useful details, not just a zoom
  or crop of the hero. Never use uncut fabric presentations,
  flat lays or folded-cloth gallery images. Use the skill's category prompts, preserve
  actual colour/pattern/border/shape, and verify the hero is the featured media.
  For sarees add a genuine full-length side view and back view using the same
  model and styling. Order hero, side (position 2), back (position 3), then the
  complementary worn detail/view. Do not invent an unseen pallu or textile reverse;
  request missing defining source details when needed.
  Editorial styling does not establish fabric, craft or unseen product facts.
  Keep source-grounded supporting worn-product views/details for apparel and
  a wider tabletop lifestyle image with notebook scale context for miniatures,
  and genuine object details for other products. Disclose illustrative scale when
  miniature dimensions are unmeasured; see the skill's MIN prompt. Never use shopping-app screenshots.

- **Image confirmation:** show the complete final image set after draft preparation
  and obtain one explicit user confirmation before publication. Keep the listing
  DRAFT/READY_TO_PUBLISH while waiting; reuse approval only for unchanged images.

After each batch, audit for duplicate titles, shared descriptions, blank or duplicate
SKUs, missing product types and weight defaults/pending categories, and record the results in
[store-status.md](../store-status.md).
