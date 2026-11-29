# Project overview

## What this is

The Shopify Online Store 2.0 theme for **Periwinkle**, a store that is
**miniatures first** (small objects in porcelain, bone china, hand-blown glass
and wood) and also sells clothing rooted in Indian textile traditions (sarees,
salwar suits, dupattas, jewellery). The brand began apparel-first and was
repositioned in 2026-09. Lead with miniatures in menus, heroes and home page
order.

The theme is a fork of **Dawn 16.0.0** (see `theme_info` in
`config/settings_schema.json`), restyled through theme settings and extended
with a handful of custom sections. The code is plain Liquid, CSS and vanilla JS.
There is no build step, no bundler, and no `package.json`.

## How changes flow

The repo is connected to the Shopify store through the **Shopify GitHub
integration** (theme `periwinkle-shopify-theme/main`):

- **Code changes** are made on a feature branch, opened as a PR against `main`,
  and merged. Shopify then pulls `main` into the connected theme.
- **Theme editor changes** made in Shopify admin (content, section order,
  settings, colours) are committed back to `main` automatically as
  `Update from Shopify for theme periwinkle-shopify-theme/main`.

Consequences:

- **Always pull before starting work.** Merchants edit JSON templates and
  `settings_data.json` in the admin, and those commits land on `main` at any
  time.
- Treat `templates/*.json`, `sections/*-group.json` and
  `config/settings_data.json` as **shared with the admin**. Keep edits to them
  minimal and targeted so they merge cleanly with admin-side commits.
- `config/settings_data.json` warns that it is auto-generated and may be
  overwritten.
- Prefer section **settings** to hard-coded content, so the merchant can change
  things without a code change.

## Running the theme locally

```bash
shopify theme dev --store muzmvk-t1.myshopify.com
```

This serves the working copy at **http://localhost:9292** against live store data,
and hot-reloads CSS and section changes as you save. Useful paths:

| Page | URL |
|---|---|
| Home | http://localhost:9292/ |
| Our Story | http://localhost:9292/pages/our-story |
| The Unbroken Thread | http://localhost:9292/pages/the-unbroken-thread (before the page exists: `/pages/our-story?view=community`) |
| A collection | http://localhost:9292/collections/periwinkle-sarees |

Notes:
- The store is `muzmvk-t1.myshopify.com`. The first run asks you to
  log in through the browser.
- Changes to `templates/*.json` and theme settings made **in the local editor
  preview** can be pushed back to the store. Keep local work to code and let the
  merchant own content, so the "Update from Shopify" commits stay clean.
- `shopify theme dev` creates a development theme on the store. It is not
  published, and it is removed after a period of inactivity.

## Directory map

| Path | What's there |
|---|---|
| `layout/theme.liquid` | Page shell: fonts, colour scheme → CSS variables, global scripts, header and footer groups |
| `layout/password.liquid` | Password page shell |
| `templates/*.json` | Page templates, meaning an ordered list of sections with their settings. `page.our-story.json` is custom. |
| `templates/gift_card.liquid` | Gift card page (Liquid template) |
| `sections/` | Dawn sections plus the custom `periwinkle-*` sections. `header-group.json` and `footer-group.json` define the header and footer. |
| `snippets/` | Reusable partials. Custom or heavily modified: `header-logo`, `header-mega-menu-cards`, `header-drawer` |
| `assets/` | CSS (`base.css`, `component-*`, `section-*`), JS (`global.js` plus per-feature files), SVG icons |
| `config/settings_schema.json` | Theme settings definition (adds the header wordmark settings) |
| `config/settings_data.json` | Current theme settings: colour schemes, fonts, radii, cart type… |
| `locales/` | Translations. Only `en.default*.json` has been updated for custom settings. |
| `docs/` | These docs |
| `product-ops/` | Scripts that build the Apple Shortcuts. See [product-operations/](product-operations/README.md). Not part of the theme. |

## Page composition (launch review, 29 November 2026)

### Header and footer

The PR selects `launch-main-menu` and `launch-footer-shop`, both with six stocked
categories: Miniatures, Sarees, Salwar Kameez, Dupattas & Stoles, Jewellery and
Home Decor. The same header menu drives mobile. Footer Explore and Help retain
the story/contact/community/journal and policy links. The live theme still uses
its original menu handles until this PR is merged.

### Homepage (`templates/index.json`)

1. Slideshow, miniatures first.
2. The Collector's Shelf, four Miniatures.
3. Wear the Craft, four apparel/jewellery categories; Salwar Kameez uses the
   approved cream SKZ-004 hero via Image from product.
4. Made for the Home, four Home Decor products.
5. Coming Soon, unchanged at Sagar's request.
6. Our Story.

Empty material/craft showcases and the duplicate jewellery editorial are
retained as disabled sections. `/collections` uses a curated six-category list.
See [the launch audit](launch-audit.md) before enabling deferred categories.

### Our Story (`templates/page.our-story.json`)
- A single **Peri story timeline** section titled "A Dream *Stitched in
  Time*", with chapter, colour swatch, list and closing blocks.
- The merchant must create a page in admin with handle `our-story` and assign
  it the `page.our-story` template.

### Journal index (`templates/blog.json`)
- A single **Peri journal index** section: header, topic filters, the latest
  story as a split card, then a grid of story cards.

### Journal article (`templates/article.journal.json`)
- A single **Peri journal article** section. Assign it per post in admin
  (*Theme template → journal*). Per-post gallery and shop link come from the
  `custom.gallery`, `custom.shop_link` and `custom.shop_label` metafields.

### The Unbroken Thread (`templates/page.community.json`)
- A single **Peri community** section: the front door for the grief-stories
  community, with a story form (Shopify contact form) and links to Substack.
  Needs a page with handle `the-unbroken-thread` using the `page.community`
  template.

### Product (`templates/product.json`)
Main product (sticky info, stacked gallery) → Disclosures → Related products
("You may also like").

### Collection
Collection banner → product grid.

## Key theme settings

| Setting | Value |
|---|---|
| Fonts | Cormorant (headings), DM Sans (body) |
| Page width | 1300px |
| Cart | Drawer, with notes enabled. Empty-cart collection: `periwinkle-miniatures` |
| Animations | Reveal on scroll **off**. Hover **3D lift** |
| Corners | 4px buttons, inputs, pills, popups, badges. 0 on cards and media |
| Predictive search | On, shows price |
| Currency code | Off |
| Social links | Facebook and Instagram |

See [design-guide.md](design-guide.md) for the full visual system.

## Store content notes

- **Menus**: `main-menu` has six top-level menus. Sarees is the only one where
  every child collection has a 4:5 poster image, so it is the only menu that
  currently renders as cards (see
  [customizations.md](customizations.md#mega-menu-with-collection-cards)).
- Collection "poster" artwork is portrait 4:5. Per-section upload sizes are in
  the [asset spec](design-guide.md#61-asset-spec).
- Miniatures section images were left unset for the merchant to upload.
