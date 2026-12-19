# Product review before launch

**Temporary.** The client checks each live product on the storefront and leaves
her answer in a box on the product page. Remove all of it before launch.

## For the client

1. Open <https://periwinklebysherry.com> and enter the storefront password.
2. Open the review link:
   <https://periwinklebysherry.com/collections/all?view=review>
3. Tap **Start reviewing**. On each product, scroll to the lavender box below the
   product. Tap **Looks good**, or tap **Needs changes**, write what to correct and
   tap **Save changes**.
4. Tap **Next product**.
5. Tap **Send my answers** every 20 products or so, and whenever you stop. If
   Shopify asks you to confirm you're not a robot, do that and tap Submit.
6. To carry on another day, open the review link again.

Enter the password first. Shopify sends a locked visitor to the password page and
then to the home page, so the review link is lost and has to be opened again.

**Answers stay on her device until she sends them.** Clearing the browser's data
before then loses them. She should use one phone or computer, and not a private
window.

## Where the reviews are stored

Reviews are stored in **Shopify**, not in the iCloud Periwinkle Operations folder.

| Stage | Where the answer is |
|---|---|
| Answered, not sent yet | Only in the browser on the client's phone or computer |
| Sent | In Shopify, as a hidden comment on the **Product review notes** article in the **Product review** blog |
| Being processed | Also copied to `product-ops/local/product-review/` on the operator's Mac. Git ignores this folder, so the copy is never uploaded to GitHub |
| Finished | Deleted from Shopify once the operator approves. The copy on the Mac stays |

The reviews never go into the Register. An approved price or material correction
still updates the Register through its usual steps.

## Processing the notes

Ask the agent to run **add-products** with `review`. It reads the notes, proposes
corrections and waits for approval before changing a product. The steps are in
[review corrections](../.claude/skills/add-products/references/review-corrections.md).

You can also see the notes in Shopify admin, under the blog posts' comments. Leave
them unapproved: approving a comment makes it visible on the review article.

## How it works

| Part | Where |
|---|---|
| Review box and start page | `sections/periwinkle-product-review.liquid`, with its CSS and JS in `assets/` |
| Start page template | `templates/collection.review.json`, opened with `?view=review` |
| "Answers sent" page template | `templates/article.review.json`, used by the review article |
| Placement on product pages | The `product-review` entry in `templates/product.json` |
| Saved answers | Comments on the article `notes` in the blog `product-review`, held for moderation |

- Answers are sent in batches because Shopify shows a robot check after repeated
  comments. One send per product would have hit it constantly.
- An answer is marked as sent only after Shopify confirms it. If a send fails, or
  the robot check is abandoned, the answers stay on the device to send again.
- Products are ordered by SKU, so each category stays together.
- The link only hides the box. It isn't security: the storefront password is what
  keeps the public out, so leave it on during the review.

## Remove it before launch

1. Process the remaining notes, and save a copy of all comments to the ignored
   `product-ops/local/product-review/` folder.
2. In a PR, remove the `product-review` entry from both places in
   `templates/product.json`. Delete `templates/collection.review.json`,
   `templates/article.review.json`, `sections/periwinkle-product-review.liquid`,
   `assets/section-periwinkle-product-review.css` and
   `assets/periwinkle-product-review.js`.
3. After the PR is live, delete the **Product review** blog in Shopify admin. This
   permanently deletes its article and comments.
4. Remove the `review` mode and its reference from the add-products skill, and
   update this page, [customizations.md](customizations.md) and
   [store-status.md](store-status.md).
