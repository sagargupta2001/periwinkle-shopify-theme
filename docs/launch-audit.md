# Launch audit — 29 November 2026

The launch catalogue is **28 active products across six categories**. Sarees
004/005 remain drafts for image refinement; Gifting and Readymades are deferred.
This audit prepares the storefront for review. It does **not** establish that a
live payment, delivery, return, credit redemption or cash refund has succeeded.

## Changes prepared in PR #33

- Desktop and mobile navigation, plus Footer Shop, show Miniatures, Sarees,
  Salwar Kameez, Dupattas & Stoles, Jewellery and Home Decor. Gifting,
  Readymades and empty Heirloom are absent.
- Shopify menus `launch-main-menu` (284417425431) and `launch-footer-shop`
  (284417458199) were created for staging. The PR selects them; existing live
  menus were preserved. Merging deploys the new menu selection through the
  GitHub-linked theme.
- The approved homepage is hero → Collector's Shelf → Wear the Craft →
  Made for the Home → **Coming Soon unchanged** → Our Story. Empty material
  and craft showcases and the duplicate jewellery editorial are disabled,
  retaining their settings for later.
- The Salwar Kameez tile uses the already-approved SKZ-004 cream outfit hero,
  through a product-image setting. Its collection target stays the same.
- The collections directory is curated to the same six launch categories.
  The empty-cart recommendation now leads to Miniatures.
- Phone header layout fits the logo, menu, search, account and cart within
  the viewport. The shipping announcement matches the inclusive ₹10,000
  free-shipping threshold.

## Verified

| Area | Evidence / result |
|---|---|
| Catalogue | 28 active launch products: SAR 3; SKZ, DUP, JEW, HOM, MIN 5 each. SAR-004/005 remain drafts. |
| All published content pages | Shopify has three published pages (Our Story, Contact, Community), one published journal article; all included in the crawl. |
| Link crawl | 50 local-preview HTML routes returned successfully, including all 28 products, six launch collections, All Products and its second page, the collections directory, pages, journal, four footer policies, search and cart; no Liquid errors found. |
| External destinations | Substack publication/subscribe, Facebook, Instagram and Shopify destinations returned HTTP 200. This does not verify account ownership or form delivery. |
| Images | 203 distinct image URLs in that crawl returned successfully. This checks availability, not the factual accuracy of every image. |
| Responsive layout | Homepage/header inspected around 375, 768, 1024 and 1440 CSS px, plus a narrower phone view. No horizontal overflow after the header fix. |
| Mobile pages | Our Story, Community, Contact, journal index/article and MIN-003 inspected; no horizontal overflow found. Forms render with labels and required fields; messages were not submitted. |
| Navigation | Six category links present in phone drawer and desktop header/footer; phone account/cart visible. |
| Collection controls | Mobile filter drawer opened; Price low-to-high sorting returned all five Miniatures in ascending order. Account dialog opened with email sign-in and Orders/Profile links. |
| Theme validation | Shopify local Theme Check passed all nine changed theme files; 77 existing operations/shortcut tests passed in a temporary environment with PDF dependencies. |
| Cart | MIN-003 added through the product button; drawer and cart showed one item at ₹1,250. Removal restored the originally empty cart. |
| Checkout entry | Redirects to the real storefront password screen. Payment/shipping completion has not been tested. |
| Shipping setup | One domestic India profile, six active weight rates ₹249–₹499; no locations without rates. |
| Free shipping | Automatic discount ACTIVE, minimum subtotal ₹10,000, no end date. |
| Location | Shop location has Villa #6 / Palm Meadows Extension / Bengaluru 560066 address populated; courier mapping still needs checking. |
| Shipping weights | Supplied averages applied to 25 variants including two draft sarees. All five Home Decor variants still have zero weights. |
| Accounts | New customer accounts enabled, login links visible, guest checkout allowed. |
| Existing orders | Only PBS1001/PBS1002 found; both September test orders. Neither is a verified live launch test or return. |

Raw audit responses and HTML remain in ignored `product-ops/local/processing/`
files; do not commit customer, checkout, register or authentication data.

## Remaining before launch

| Item | Owner / next action |
|---|---|
| Merge and live smoke test | Sagar reviews PR #33; after merge, verify the connected theme selected the staged menus and repeat the live mobile/menu checks. |
| Policy details | Client is arranging registered address, business type, GSTIN/status and support days/hours. Explicitly deferred by Sagar on 29 Nov. Contact, Legal Notice, Privacy and Terms retain placeholders. Do not invent or publish assumed values. Confirm tax wording/settings with these details. |
| Home Decor shipping | Client supplies averages; apply and verify checkout rates. Zero-weight Home Decor baskets currently fall into the lowest weight bracket. Confirm parcel/packaging weights in Shiprocket as well. |
| Razorpay live mode | Requires authenticated Shopify Admin → Settings → Payments → Razorpay. Check current state, disable test mode if enabled, save and read back. The connector cannot expose/change this gateway setting. Do not infer live mode from old paid test orders. |
| Storefront password | Still enabled, as observed at checkout. Keep it until launch approval; use the storefront password for prelaunch checkout testing. Removing protection is a separate launch action. |
| Sender email | Verify Settings → Notifications → sender domain authentication, then receive a real confirmation/tracking email. Root TXT currently authorises GoDaddy and DMARC is quarantine; this alone does not prove whether Shopify DKIM CNAMEs are configured. Use the exact records Shopify provides. |
| Shiprocket | Confirm pickup mapping, order sync, package weight, serviceability, label/tracking and actual delivery. App installation is not evidence of a successful fulfilment. |
| Live order / return | Sagar will place/pay for MIN-003 himself once ready; use the checklist below and record the real order number/results. |
| Return/account settings | Verify return rules and self-serve returns if wanted, store-credit checkout visibility and same-email sign-in. Email-based return requests remain the currently published process. |
| Forms / external services | Check receipt of an authorised contact/newsletter test and confirm the Community Substack destination. Substack/social URLs resolved successfully; confirm account ownership and the map pin, and check delivery of authorised form submissions. |
| Editorial fact | Client to confirm the journal's “Milano glass” wording/material attribution. Do not automatically replace it with “Murano”. |
| Physical labels | Discard old dummy labels/test posts before using real SKUs; confirm NIIMBOT printing on the client's phone. |

## Live order and return checklist

Recommended product: **PBS-MIN-003 — Blue Bird Miniature with Gold-Toned
Details**, `/products/blue-bird-miniature-with-gold-toned-details`.
Price ₹1,250, shipping weight 250 g, one available piece at audit time.
Expected domestic shipping is ₹249, total **₹1,499**, subject to the final
checkout address/rate. Earrings are excluded from ordinary returns, so they
are unsuitable for this test.

1. After live-mode verification, Sagar opens the public product URL (entering
   the storefront password while protected), supplies his buyer details and
   completes payment himself. Confirm the final amount before paying.
2. Verify the Shopify order is **not a test**, payment is captured, amount,
   SKU and shipping rate are correct, stock is committed, and the buyer
   receives confirmation. Keep private order/customer details out of Git.
3. Verify Shiprocket import/pickup/package weight, fulfil with the real
   shipment/tracking, and confirm tracking email and delivery. Do not invent
   tracking or mark an unshipped parcel delivered just to pass the checklist.
4. Request a change-of-mind return through the published support channel
   within seven days of delivery. Verify the request/reply, create the
   return, and inspect the received item before approving/restocking it.
5. For that policy path, issue **₹1,250 store credit**, excluding original
   shipping, with the published 12-month validity. Confirm the same-email
   customer account can see and use it at a later checkout. Do not also
   refund that same value to the original payment method.
6. If testing Razorpay cash refunds too, agree a separate eligible refund or
   cancellation/amount first. Verify its provider transaction and eventual
   receipt. A cancellation/refund does not prove delivery and returns work.
7. Reconcile Shopify stock and the operations register from fresh evidence;
   restock only the returned saleable piece. Record what actually passed,
   what failed, and any courier/payment fees. No live order has been placed
   as part of this audit.

Shopify references: [test orders](https://help.shopify.com/en/manual/checkout-settings/test-orders/processing-test-order),
[processing returns](https://help.shopify.com/en/manual/fulfillment/managing-orders/returns/processing-returns),
[sender authentication](https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/setup-your-email).
