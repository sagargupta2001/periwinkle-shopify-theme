# Build 28 quantities and restock requests

New Product asks for the initial number of identical pieces under the same SKU.
It starts at **1** and saves the quantity on the current row and original
submission. The listing workflow initializes Shopify stock from that value.
Older submissions without a quantity use 1. After publication, read current
stock from Shopify.

**Update Stock → Add stock to this SKU** queues a positive number of pieces to
add to a live product. The operator reads the amount in **Process Stock
Requests**, applies it to the existing Shopify inventory and confirms completion
in the shortcut. The request history records the amount requested.

The client can record two-piece salwar sets in Fabric / material using a separate
sentence such as “Set includes: top and bottom only” or “Set includes: top and
dupatta only”. The listing shows the included pieces separately from the fabric
disclosure.

PBS-SKZ-018 was archived as a duplicate of PBS-SKZ-017. The original files
remain in Drive and the retirement record reserves 018.

## Installation

Replace the client’s Client bundle and Sagar’s Client and Operator bundles with
the copies signed for each account. From Files, the client opens
**Periwinkle Operations → Shortcut Exchange → Build 28**. Sagar opens
**Periwinkle Install - Sagar → Build 28**. Choose Replace for each installed
tile. Confirm Build 28 in all three menus before
using quantity entry or submitting add-stock requests. Test the default and a
non-default quantity in a test submission, then review a test restock request
from the Operator bundle. Leave the shared minimum build at its current value
until the replacement and iPhone checks are confirmed.
