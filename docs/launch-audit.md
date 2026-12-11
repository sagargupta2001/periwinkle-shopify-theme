# Launch audit — 29 November 2026

The launch catalogue is **28 active products across six categories**. Sarees
004/005 remain drafts for image refinement; Gifting and Readymades are deferred.
The storefront audit ran on 29 November. On 30 November, PBS1003 established a
successful live payment, Shopify/Razorpay refund transaction, stock restoration,
Shiprocket import and buyer-confirmed confirmation/refund-initiation emails.
Receipt of money back in the buyer's payment account, delivery, returns, credit
redemption and gateway settlement remain unverified.

Shiprocket follow-up: **30 November 2026**, after Sagar logged into its dashboard.
KYC follow-up: **10 December 2026** — Sagar checked the client's owner account
and reports Domestic KYC is verified through Aadhaar. His separate operations
account lacks KYC access, explaining the earlier conflicting view. This is
owner-account confirmation relayed by Sagar, not an independent agent inspection.

## Changes deployed through PR #33

- Desktop and mobile navigation, plus Footer Shop, show Miniatures, Sarees,
  Salwar Kameez, Dupattas & Stoles, Jewellery and Home Decor. Gifting,
  Readymades and empty Heirloom are absent.
- Shopify menus `launch-main-menu` (284417425431) and `launch-footer-shop`
  (284417458199) were created for staging. PR #33 merged on 29 November
  (1272c1a). Fresh reads of Shopify MAIN theme files verified both menu
  selections, the homepage changes and the mobile header fix. Its mobile
  screenshot also showed the approved layout and six-category footer.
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
| Checkout | Password remains enabled. Sagar completed the real checkout for PBS1003 on 30 Nov; ₹1,250 item + ₹249 shipping = ₹1,499. Courier booking/delivery untested. |
| Shipping setup | One domestic India profile, six active weight rates ₹249–₹499; no locations without rates. |
| Free shipping | Automatic discount ACTIVE, minimum subtotal ₹10,000, no end date. |
| Location | Shopify shop location and Shiprocket primary pickup both use the confirmed Villa #6 / Palm Meadows Extension / Bengaluru 560066 origin. Shiprocket pickup saved/verified by Sagar and primary selection verified on 30 Nov. |
| Shipping weights | Supplied category averages applied to launch variants including two draft sarees. All five Home Decor individual values saved/read back: HOM-001/005 1,000 g each (2 December), HOM-002 850 g, HOM-003 750 g, HOM-004 1,000 g. Packaging inclusion is unconfirmed. |
| Accounts | New customer accounts enabled, login links visible, guest checkout allowed; Allow customers to see and spend store credit is enabled in Admin. |
| Payments | PBS1003: test:false, successful ₹1,499 non-manual Razorpay SALE and REFUND. Shopify now REFUNDED, total refunded ₹1,499, FULFILLMENT_NOT_REQUIRED. Refund transaction processed 30 Nov, 10:28 AM IST. Buyer payment-account credit and merchant settlement remain unverified. |
| Return settings | Default return rules: 7 days from delivery, customer provides return shipping, 0% restocking fee. Self-serve Return and Cancel buttons are off; no settings changed. |
| Sender verification | Shopify Authenticated; six CNAMEs verified. Sagar confirmed order-confirmation inbox receipt and refund-initiation emails from both Shopify and Razorpay for PBS1003. Tracking/support-email delivery remains untested. |
| Billing readiness | Saved payment method present and all seven displayed past bills paid. Shopify shows an India billing-address-format warning; owner should review the address. No billing details changed. |
| Shiprocket access | Dashboard accessible after Sagar logged in on 30 Nov; prior phone-screen blocker cleared for this session. Wallet displays ₹500. Periwinkle By Sherry channel 12013246 is Connected and enabled, points to https://muzmvk-t1.myshopify.com, and fetches all unfulfilled orders. Last order sync shown: 30 Nov, 09:06 AM; inventory Never Synced. No sync settings changed or shipment booked. |
| Shiprocket pickup | Sagar saved/verified “Periwinkle Bengaluru Warehouse”, Villa #6, Bengaluru 560066, on 30 Nov. Fresh list read shows VERIFIED, active and Pickup Available. Set it as primary; Shiprocket returned “Primary Address Updated” and its PRIMARY badge moved to Bengaluru. Existing Cuttack pickup retained as a secondary address. Full contact details are omitted here. |
| Shiprocket KYC | DONE per Sagar's 10 Dec owner-account check: Domestic KYC shows Aadhaar verified. His separate operations account cannot access/complete KYC, explaining the earlier GST/Aadhaar entry screen. No repeat KYC submission needed; no identity data entered by the agent. This does not determine GST registration obligations. |
| Existing orders | PBS1001/PBS1002 are September test orders. PBS1003 is the first live payment/refund test: MIN-003 quantity 1, ₹1,499 total. Available stock went 1 → 0 → 1 after user-submitted refund/restock. No manual quantity reset or extra store credit issued. |
| Live order import | PASS: PBS1003 appeared in Shiprocket, 30 Nov 10:23 AM, prepaid ₹1,499 with Periwinkle Bengaluru Warehouse, NEW and AWB Not Assigned. Import was delayed after initial sync/refresh; no duplicate order created. |
| Refunded-order cleanup | Refund alone left the imported Shiprocket entry NEW. With Sagar's explicit approval, cancelled only PBS1003 in Shiprocket, with “Cancel order on channel as well” unchecked. Success toast and CANCELED row verified; no AWB assigned. Fresh Shopify read remains REFUNDED, cancelledAt:null, stock 1, one successful ₹1,499 refund. |

Raw audit responses and HTML remain in ignored `product-ops/local/processing/`
files; do not commit customer, checkout, register or authentication data.

## Remaining before launch

| Item | Owner / next action |
|---|---|
| Deployment | PR #33 merged; verified MAIN theme menu/settings/CSS and mobile rendering. Public storefront remains password-protected. |
| Policy details | Client is arranging registered address, business type, GSTIN/status and support days/hours. Explicitly deferred by Sagar on 29 Nov. Contact, Legal Notice, Privacy and Terms retain placeholders. Do not invent or publish assumed values. Confirm tax wording/settings with these details. |
| Home Decor shipping | All five individual weights saved and verified; HOM-001/005 were supplied and set to 1,000 g each on 2 December. Check packed parcel weights/dimensions and the resulting checkout bands; packaging inclusion in the supplied values is unconfirmed. |
| Razorpay live mode | DONE: PBS1003 live sale and refund SUCCESS. Buyer to confirm eventual ₹1,499 payment-account credit; merchant settlement remains separate. |
| Storefront password | Still enabled, as observed at checkout. Keep it until launch approval; use the storefront password for prelaunch checkout testing. Removing protection is a separate launch action. |
| Sender email | Authentication, order confirmation and Shopify/Razorpay refund-initiation receipt DONE for PBS1003. Tracking/support-email delivery still needs testing. |
| Shiprocket | Pickup and real order import verified; Aadhaar KYC confirmed by Sagar from the owner account on 10 Dec. PBS1003 cancelled after refund; no dispatch. Next check packed weight/dimensions, destination serviceability and the quoted charge on a separate shipping test. Tracking/delivery untested. The earlier ₹500 wallet display is not a current balance check or guarantee of sufficient funds. |
| Shopify billing address | Review the India address-format warning in Billing. Saved payment method and paid bills are present; no failed payment or missing-card blocker was established. |
| Live order / return | PBS1003 successful full ₹1,499 refund and stock restored to 1; buyer payment-account receipt pending. Actual delivery/return/store-credit path needs a separate order with packed parcel data, destination serviceability and courier charge checked. KYC blocker cleared by owner-account confirmation. Do not issue store credit for PBS1003. |
| Return/account settings | Store-credit visibility/spending enabled; seven-day default rules verified. Self-serve returns/cancellations off; retain email-based requests. Real same-email redemption and return handling remain untested. |
| Forms / external services | Check receipt of an authorised contact/newsletter test and confirm the Community Substack destination. Substack/social URLs resolved successfully; confirm account ownership and the map pin, and check delivery of authorised form submissions. |
| Editorial fact | Client to confirm the journal's “Milano glass” wording/material attribution. Do not automatically replace it with “Murano”. |
| Physical labels | Discard old dummy labels/test posts before using real SKUs; confirm NIIMBOT printing on the client's phone. |

## Deferred until after launch

Client shortcut weight entry/correction, persistent register fields, CSV/Numbers
weight columns and the copied photo-caption weight are recorded in
[Shortcut improvements](product-operations/improvements.md#after-launch-capture-each-products-weight).
No shortcut/schema rollout was started during this audit.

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
   what failed, and any courier/payment fees. PBS1003 is the live payment/refund
   test; it does not establish delivery or a physical return.

Shopify references: [test orders](https://help.shopify.com/en/manual/checkout-settings/test-orders/processing-test-order),
[processing returns](https://help.shopify.com/en/manual/fulfillment/managing-orders/returns/processing-returns),
[sender authentication](https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/setup-your-email).
