# SKU codes

The reference list of category codes used in SKUs (`PBS-<CODE>-<NNN>`).
`PBS` stands for **Periwinkle by Sherry**. The client picks the category in the
[New Product](product-operations/new-product.md) shortcut, which suggests the next
number. The client's notebook is no longer used (decision 23).

Numbers have at least three digits and keep growing past that: `PBS-DUP-001`,
`PBS-DUP-999`, `PBS-DUP-1000`.

The client sent this list on 4 November 2026.

| Code | Full form | Numbering |
|---|---|---|
| SAR | Saree | Continues the existing sequence. Set its starting number before first use. |
| SKZ | Salwar Kameez | Continues. USS and SKR (a misspelling) are being folded in; see [sku-audit.md](sku-audit.md). Set its starting number before first use. |
| MIN | Miniature | Continues. Set its starting number before first use. |
| RED | Readymades | Not used yet |
| DUP | Dupatta | **Restarted at 001 in November 2026.** The old numbers are retired; see [archive/dupattas-before-rebuild-2026-11.csv](archive/dupattas-before-rebuild-2026-11.csv). |
| HOM | Home Decor | New code, with no existing products |
| HFR | Home Furnishing | Build 22: household textiles (bedding, cushion covers, table linen, curtains and rugs). Starts at 001 when none exist; keeps the usual editable suggestion. Separate from HOM decorative objects. |
| JEW | Jewellery | 9 existing products use it. Where numbering continues from is to confirm, before first use. |
| ACC | Accessory | Pouches and other accessories, from build 34. Starts at 001. One SKU per colour; see [accessories and colours](product-operations/accessory-colours.md). Added after the client's list. |

## Codes not on the client's list

These aren't on the list above. Don't use them for new products. What happens to the
products that already carry them is still to confirm with the client.

| Code | Seen on | Likely replacement, to confirm |
|---|---|---|
| EPJ | 32 jewellery products | JEW |
| CMS | 10 home decor products | HOM |
| GIFT | No products | None. Gift-worthiness is the `gift` tag (decision 1). |
| BAG | No products. It was only proposed in the SKU audit. | ACC. Confirm with the client before using it for larger bags. |

Retired codes: **USS** and **SKR**, both replaced by SKZ. "SKU" was also used
on some products as if it were a code. It was never a real code, and those
products are being renumbered.
