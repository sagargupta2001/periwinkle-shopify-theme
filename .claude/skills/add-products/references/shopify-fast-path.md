# Verified Shopify fast path

Use [compact context and evidence capture](low-usage.md) during execution. Read
this recipe once per fresh processing session and reuse it across products and
approval replies; it is not a per-SKU setup checklist. Save full actual responses
privately, inspect all fields/errors, and print compact outcomes only.

Observed on the first live product, 22 November 2026, using Admin API 2026-10.
This is a reusable operation recipe, not permission to bypass current schema
validation, row checks or tool approvals. If the API version changes or a field
is rejected, inspect that field; do not start broad schema discovery again.

## What slowed the first run

The first run repeatedly looked up operation/type shapes, made separate reads
for already-known values and waited on an upload widget with no returned files.
Image generation itself took about 24 seconds for the fabric view and 19 seconds
for its detail; the later model-led hero took about 45 seconds. These are observed
durations, not a promised SLA. The missing editorial hero caused avoidable rework.

The second SKU completed using the revised route: its hero/detail calls took
about 21/24 seconds, batch collection/location/publication/colour context was
reused, no schema rediscovery or upload widget was needed, and product/variant/
colour/media/inventory updates were combined after file-readiness and quantity
checks. Final reads verified both listings and an empty queue. Reuse this route
without dropping image QA, compare-and-set stock guards or logged register writes.

## Resolve once per batch

- Confirm store/domain/currency; the live store's myshopifyDomain is
  muzmvk-t1.myshopify.com and its public domain is periwinklebysherry.com.
- Freeze the register candidate list, note pending transactions/stock requests,
  and search current and legacy SKU forms in one read. Check exact returned SKUs.
- Resolve category collections by handle, active Shop location, Online Store
  publication and the relevant existing colour metaobjects once. Reuse this
  batch context for the next SKU, not IDs from a different store or old session.
- Publications expose catalog.title in the current schema; identify Online
  Store through that title. Do not rediscover or assume a Publication.name field.
- SAR taxonomy aa-1-23-2-1 was verified as Saris; confirm a different category's
  mapping only when that category is first encountered in the batch.

Read only the current category's image prompt. While images generate, prepare
grounded title/description/SEO, validate prices and construct the known mutation
variables. Batch independent reads; keep dependent mutations/checkpoints sequential.
Avoid displaying large schema dumps or re-reading every skill/reference per SKU.

## Per-product operation sequence

1. Snapshot/claim only this SKU. Miniatures use a styled product hero followed by
   a wider tabletop lifestyle image with illustrative notebook scale, following
   the MIN prompt. Generate the finished worn-product hero plus a
   complementary worn view with a different pose or drape for apparel; DUP adds
   a third seated worn view after the standing support. Jewellery
   uses an Indian-model face close-up wearing hero and a product-only tabletop
   image second. For sarees add genuine side and back views, ordered hero, side,
   back, complementary worn view. Inspect the complete set before
   upload. Draft inputs use the row's
   current price/cost and no gift tag for any category.
2. After the exact collision check, use synchronous `productSet` to create one
   DRAFT when the connector supports it. Include category, collections,
   handle, SEO, existing colour/fabric references and the one Default Title
   variant with exact SKU, cost, price, inventory tracking, tax and shipping
   settings. Persist the returned product, variant, inventory-item IDs and
   handle immediately. Leave stock initialization to the separate guarded write.
   `productSet` replaces list fields on existing products, so use narrow
   updates when resuming a saved draft.
3. If using separate creation and setup, configure category/handle/SEO with
   `productUpdate`, cost and variant settings with `productVariantsBulkUpdate`,
   and colour references with `metafieldsSet`. Inspect every userErrors array
   because separate roots can succeed independently.
4. Upload the final images through the known working route below, checkpoint each
   successful file ID, and attach the existing IDs with fileUpdate. Initialize stock
   once to the Register's initial quantity using the verified Shopify quantity
   and persisted idempotency key. Never
   repeat initialization on a resumed ACTIVE listing.
5. Read the complete draft once: content/SEO, current row prices, one default
   variant, inventory, category/colour, fabric label names on clothing, intended collections, no gift tag or gift
   collections, READY media and the actual featured hero. Record READY/link.
6. Follow the active image review procedure in the skill and record the decision
   against the exact ordered hashes. With delegated approval, proceed directly
   after the verified draft and source checks. Then recheck pending stock/current
   row, activate and publish only to Online Store.
   One fresh final query verifies all receipt fields and publication; then the
   helper records LIVE. Clean local working image copies after verified attachment.

Reuse these operation shapes on the next SKU. Do not replace fresh final reads
with an earlier draft result, or batch-claim all NEW products before their turn.

## Working image upload and ordering

The first upload_file(chatFile=workspace-copy) rendered an automatic upload
widget but two reads returned no files. upload_image(imageFile=the ORIGINAL
image_gen output path, filename=stable SKU/hash filename, alt=description)
then returned permanent file IDs/URLs without a merchant picker. This direct
route also succeeded for the detail and model-led hero. Prefer the working
noninteractive route for this environment. If a tool requires upload_file first,
pass the original generated chat path, check its app update/get_uploaded_files,
then use the direct route after a bounded failed handoff; avoid minutes of polling.
Before retrying an ambiguous upload, check Files for the SKU/hash to prevent copies.

When `upload_image` is absent, use the staged route verified on the dupatta
batch and PBS-SAR-011. Request the final filenames together with
`stagedUploadsCreate`, POST each exact reviewed file to its returned HTTPS
target using the returned multipart fields and file part last, then use
`fileCreate` with the returned `resourceUrl` and the exact filename. Keep
upload parameters private. Use one file-readiness query for all returned IDs
before attaching them by reference. If the attachment reply is delayed, inspect
the actual Shopify media in the draft audit before attempting another write.

Keep project/cache copies for inspection only. The path actually used for upload
must remain available until the upload has returned a real file ID. fileUpdate
requires READY files; attach with referencesToAdd:[productId], never by CDN URL.
The first run verified only the two intended files existed after fallback.

For an added hero: attach it to the existing product, then productReorderMedia
with moves:[{id:heroFileId,newPosition:"0"}]. MoveInput.newPosition is an
UnsignedInt64 serialized as a decimal string. Check mediaUserErrors, poll the
returned job until done, then verify media[0] equals the hero. Preserve supports.

For approved saree side/back additions, attach the two files and reorder only
those IDs with moves:[{id:sideFileId,newPosition:"1"},{id:backFileId,newPosition:"2"}].
These are zero-based positions, so hero stays first, side is second and back third.
Poll the job and verify all media IDs in order, not just the featured image.

## Current mutation field details

- ProductUpdateInput: category, handle, seo:{title:"",description}, status; the
  returned seo.title may be null when intentionally left empty.
- ProductVariantsBulkInput: price, taxable:false, inventoryPolicy:DENY and
  inventoryItem:{cost,tracked:true,requiresShipping:true,measurement:{weight}}.
  Apply the category-average grams in [listing rules](shopify-listing.md#price-inventory-and-media);
  use snapshot.shippingWeight and leave Home Decor/Home Furnishing pending until individual weights are supplied.
- Existing shopify.color-pattern definition: list.metaobject_reference. Read its
  existing definition/type, reuse plain colour metaobjects and use metafieldsSet;
  compareDigest:null guards an initial write where the field was verified absent.
- inventorySetQuantities: name:"available", reason:"correction", quantities
  with inventoryItemId, locationId, quantity and changeFromQuantity. The current
  schema uses changeFromQuantity, not the legacy compareQuantity input.
- Put @idempotent(key:$key) on the inventorySetQuantities field. Use the job's
  saved UUID; do not generate another key during a retry. Query the current level
  first. inventoryActivate is only needed if no level is active.
- publishablePublish: id and input:[{publicationId:onlineStoreId}]. Verify
  publishedOnPublication(publicationId:onlineStoreId); ACTIVE alone is insufficient.

Live corrections are explicit exceptions, not intake replays. Remove only the
requested tag with tagsRemove, add/reorder media by ID, then verify. Preserve
the register's LIVE state, publishedAt, SKU, price and stock. The original
publication receipt is historical; store correction evidence separately and
update current media checkpoints without emitting another publish transition.
