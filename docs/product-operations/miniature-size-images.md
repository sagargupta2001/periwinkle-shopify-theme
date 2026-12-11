# Miniature dimension and scale images

The [tracker](miniature-size-images.csv) records this optional image separately
from a product's LIVE status. Started 11 December 2026 with PBS-MIN-023. Other
miniatures have not been audited for this image; absence is not completion.

Use NEEDS_DIMENSIONS, READY_TO_GENERATE, AWAITING_IMAGE_APPROVAL,
APPROVED_PENDING_UPLOAD and COMPLETE. COMPLETE requires explicit approval for
the exact image hash, attachment to the correct Shopify product, and a fresh
query verifying its media ID/order and READY status. Record the hash, media ID
and verification time. A new source revision requires review before reuse.
Do not replace a hero or change Register publication state for this addition.

PBS-MIN-023's verified two-original gallery contains the actual pale blue cabinet
and a matching supplier dimension reference: height 14 cm, width 7.5 cm, depth
unknown. These are supplier-stated dimensions, not a new physical measurement.
The current revision removes the notebook and centers the miniature. No dollhouse
scale ratio is established; the dimension annotations communicate its size.
The latest 4:5 image, exact prompts and source-bound review are retained under
`product-ops/local/processing/pbs-min-023-511e2f60f23a/` (ignored private assets).
The centered, prop-free `scale-size-v3.png` was explicitly approved on 11 December
2026. It is COMPLETE: after the chat upload widget failed without creating a
file, a direct staged upload succeeded. A fresh Shopify query verified all three
READY images in order, retained featured hero, size-guide media ID
`gid://shopify/MediaImage/30588060827671`, and the supplier dimensions in the
actual description. No stock, price, handle or publication mutations were made.

The reusable MIN imagery prompt now fixes the centered prop-free layout, exact
heading and supplier footer, evidence-based axis labels and verified-completion
tracking. Client-measured sources use a truthful client-measurements footer.

The size guide is third after the existing hero and notebook lifestyle view.
Description now states: “Supplier reference dimensions: 14 cm high × 7.5 cm
wide. The notebook setting and scale are illustrative; styling props are not
included.” The notebook qualification refers to the retained lifestyle image.

## Material entry for existing Shopify products

Installed 11 December 2026 through the Shopify connector: product metafield **Fabric / material**,
`custom.material`, type `single_line_text_field`, pinned in Admin, merchant-owned
so the client and operator tools can both access it. Definition ID
`gid://shopify/MetafieldDefinition/406283550743`; creation returned no user errors.
The existing category-specific Fabric, Material and Jewelry material reference
pickers are retained. No product material values have been inferred or populated.

The client can now enter known composition verbatim
on each product (or in Shopify's product bulk editor). Leave unknown values blank;
include uncertainty, blend wording and coating/component distinctions. Example:
“Resin cabinet with metal fittings” only if supplied by the client.

For a later authorized copy update, read Shopify's current material values and
Register row.material. Reconcile differences explicitly; never silently overwrite
either source. Use register_ops.py for any authorized Register synchronization.
Prepare before/after titles and descriptions for the exact selected products;
retain handles, SKU, price, stock, media and publication. Include an HTML-escaped
labelled material line and use material in titles only where useful. Blank values
add no claims. Verify actual final descriptionHtml against the supplied material.
Editing a metafield alone does not currently rewrite or display the listing copy.
