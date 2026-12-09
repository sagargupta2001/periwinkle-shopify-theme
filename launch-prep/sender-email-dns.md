# Shopify sender authentication — periwinklebysherry.com

Retrieved from Shopify Admin on 29 November 2026. Sender:
`support@periwinklebysherry.com`. Shopify reports Unverified and domain Needs setup.
The mailbox owner must separately open Shopify's verification email.

Add these six **CNAME** records in GoDaddy DNS. Names below are relative to
`periwinklebysherry.com`; use GoDaddy's default TTL. Check for conflicting existing
records first. Keep the existing Microsoft/GoDaddy MX, root SPF and DMARC records.

| Name | Value |
|---|---|
| `mailero1p` | `2a51244551fe.p516.email.myshopify.com` |
| `o1p._domainkey` | `dkim1.2a51244551fe.p516.email.myshopify.com` |
| `o1p2._domainkey` | `dkim2.2a51244551fe.p516.email.myshopify.com` |
| `mailer203` | `e41fa0841797.p360.email.myshopify.com` |
| `pdk1._domainkey.mailer203` | `dkim3.e41fa0841797.p360.email.myshopify.com` |
| `pdk2._domainkey.mailer203` | `dkim4.e41fa0841797.p360.email.myshopify.com` |

After saving, return to Shopify Settings → Notifications → Email domain
authentication and check the records. Authentication and inbox delivery remain
unverified until Shopify confirms them and a real notification is received.

## Applied on 29 November 2026

GoDaddy Domain Connect confirmed the connection succeeded. Public DNS reads
verified all six expected CNAME targets. Existing Microsoft MX, root SPF and
DMARC records remain present. Shopify reports **Propagating**; final
**Authenticated** status is pending. Sender ownership still shows Unverified;
open the verification email in the support mailbox.
