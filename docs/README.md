# Docs index

This page lists which doc to read for which task. `CLAUDE.md` imports it, so it
loads into every Claude Code session automatically. The docs themselves don't
load, so read only the ones your task needs.

## Before you start

- **Pull `main` first.** It syncs with the live theme both ways, and admin
  edits arrive as "Update from Shopify" commits.
- **Touching store data or the launch?** That covers products, collections,
  menus, tags, shipping, discounts, policies and payments. Read the *Open
  items* at the top of [docs/store-status.md](store-status.md) first, so you
  don't redo or contradict something in progress.

## Which doc for which task

| If you're… | Read | Focus on |
|---|---|---|
| New to the repo | [docs/project-overview.md](project-overview.md) | Sync workflow, directory map, what's on each page |
| Writing or editing a section, snippet, CSS or JS | [docs/conventions.md](conventions.md), then [docs/customizations.md](customizations.md) | The conventions, then the entry for the feature you're touching |
| Restyling anything: colours, type, spacing, motion | [docs/design-guide.md](design-guide.md) | Palette, colour schemes, typography |
| Changing the header, menu drawer, mega menu or slideshow | [docs/customizations.md](customizations.md) | Entries 1–5 and their gotchas |
| Working on the Our Story page | [docs/our-story-page.md](our-story-page.md) | Content model, layout, animation |
| Editing the home page or any template JSON | [docs/customizations.md](customizations.md), [docs/decisions.md](decisions.md) | Decisions 3–4; check collection handles in [docs/store-status.md](store-status.md#collections) |
| Changing collections, menus, tags or gifting | [docs/store-status.md](store-status.md), [docs/decisions.md](decisions.md) | Collections and Menus tables; decisions 1–8 |
| Adding a new product, or handling a stock change | [docs/product-operations/README.md](product-operations/README.md), [agent processing](product-operations/agent-processing.md) | Two role shortcuts (Operator: find, browse, photos); add-products requests one SKU photo at a time and completes images, publishing and logged register updates |
| Running the client's pre-launch product review, or removing it | [docs/product-review.md](product-review.md) | Review link, processing the notes, removal steps |
| Tracking miniature dimension images or existing-product material entry | [Miniature size images](product-operations/miniature-size-images.md) | Approval/upload tracker and installed Shopify material field |
| Reviewing the completed archived-catalogue removal | [Legacy catalogue cleanup](product-operations/legacy-catalogue-cleanup.md) | Deleted selection, verification and limits of the private export |
| Correcting a price, weight or material, or handling a stock request | [corrections and stock](../.claude/skills/add-products/references/corrections-and-stock.md) | Helper commands, Shopify step and receipts; decision 49 |
| Installing or testing the current Operator shortcut | [Operator build 32](product-operations/operator-three-actions.md) | Three actions, measurements, install and phone checks |
| Testing or releasing the current Client shortcut | [Client build 33](product-operations/client-build-33.md) | What changed, phone tests and release steps |
| Adding accessories, or an item in several colours | [Accessories and colours](product-operations/accessory-colours.md) | One SKU per colour, the phone test and release steps; decision 50 |
| Improving a shortcut, or looking for known bugs | [docs/product-operations/improvements.md](product-operations/improvements.md) | The list on hold until the client's phone is tested |
| Changing, recreating or sharing a shortcut | [docs/product-operations/building-and-signing.md](product-operations/building-and-signing.md), then that shortcut's page | Source scripts, role-specific builds, shared-folder releases, and iPhone behaviours; decisions 22, 27–37 |
| Recovering or recreating the operations folder | [docs/product-operations/recovery.md](product-operations/recovery.md) | Complete setup, photo links/pending metadata, SKU high-water marks and new folder references |
| Listing, duplicating or renaming products | [docs/decisions.md](decisions.md) | Decisions 9–11: titles, handles, brand names |
| Working with SKUs or product IDs | [docs/sku-codes.md](sku-codes.md), [docs/sku-audit.md](sku-audit.md) | The code list, then the inconsistencies and the target format; decisions 19, 21, 22 and 23 |
| Changing shipping, discounts, weights or payments | [docs/store-status.md](store-status.md), [docs/decisions.md](decisions.md) | Shipping and Discounts sections; decisions 12–13 |
| Changing fabric labels, or adding a fabric filter | [docs/decisions.md](decisions.md), [docs/customizations.md](customizations.md) | Decision 51; entry 17 |
| Changing contact details or policies | [docs/store-status.md](store-status.md#contact-details), [docs/decisions.md](decisions.md) | The canonical details; decision 14 |
| Preparing for launch or running the test order | [docs/launch-audit.md](launch-audit.md), [docs/store-status.md](store-status.md) | Current evidence, blockers, order and return checklist |
| Answering "why is it set up like this?" | [docs/decisions.md](decisions.md) | Search for the topic |

## All docs

- [docs/project-overview.md](project-overview.md): the store, the GitHub ↔
  Shopify sync, the directory map, and what's on each page.
- [docs/customizations.md](customizations.md): every change from stock Dawn,
  with the reasoning and gotchas.
- [docs/design-guide.md](design-guide.md): colour palette, colour schemes,
  typography, spacing, shape, imagery and motion.
- [docs/conventions.md](conventions.md): section, CSS and JS conventions,
  accessibility, and how to verify a change.
- [docs/our-story-page.md](our-story-page.md): spec for the Our Story timeline
  page.
- [docs/product-review.md](product-review.md): the temporary review box on
  product pages, how its notes are processed, and how to remove it before launch.
- [docs/launch-audit.md](launch-audit.md): 29 November storefront/Shopify audit,
  launch blockers, staged-menu dependencies and the live order/return checklist.
- [docs/store-status.md](store-status.md): open launch items, then a snapshot
  of how the store is set up today.
- [docs/decisions.md](decisions.md): an append-only log of store decisions and
  why they were made.
- [docs/product-operations/](product-operations/README.md): the Apple Shortcuts
  system for new products and stock changes, with two role shortcuts and a page for each operation.
- [Operator build 32](product-operations/operator-three-actions.md): the three-action Operator, what
  the agent took over, and why lookups are faster.
- [Client build 33](product-operations/client-build-33.md): faster Client lookups, how they
  were checked, and what remains before the client gets them.
- [Accessories and colours](product-operations/accessory-colours.md): Client build 34 and
  Operator build 35, with one SKU per colour listed as one product.
- [Miniature size images](product-operations/miniature-size-images.md): dimension-image
  tracking and Shopify material-entry workflow for existing products.
- [Legacy catalogue cleanup](product-operations/legacy-catalogue-cleanup.md): the
  completed archived-product removal and private evidence boundaries.
- [docs/product-operations/recovery.md](product-operations/recovery.md): recreate
  the complete operations folder and restore/rebind private data safely.
- [docs/product-operations/improvements.md](product-operations/improvements.md): shortcut
  fixes and ideas to pick up later.
- [docs/sku-audit.md](sku-audit.md): SKU inconsistencies, the proposed fix,
  and the questions for the client.
- [docs/sku-codes.md](sku-codes.md): what each SKU category code means and
  how its numbering runs.

## Keeping docs current

- When a PR adds a section or changes a pattern, update the matching doc in
  the same PR.
- When you change store data in the Shopify admin, update
  `docs/store-status.md`. This covers collections, menus, tags, shipping and
  discounts.
- If the change is structural, also add an entry to `docs/decisions.md`.
- When you add a doc, add it to both tables on this page.
