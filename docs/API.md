# The Canvas Co. API and browser contracts

**Phase 6 status — Approved by the project owner.** The contracts follow the approved [requirements](REQUIREMENTS.md), [architecture](ARCHITECTURE.md), and [database design](DATABASE.md). See the [Phase 7 task plan](TASKS.md).

## Conventions

- The storefront, account pages, and staff portal use same-origin, server-rendered HTML. Use `GET` for views and `POST` for actions. Successful form submissions return `303 See Other` to the page named in the contract. Forms use URL encoding, or multipart encoding when files are included.
- Browser mutations require a valid CSRF token. Protected routes use a secure session cookie. Apply ownership and action-level permissions server-side. For protected views, signed-out users go to sign-in with a validated same-origin return path. Forms submitted after session expiry return `401` with a sign-in link. Use `404` for missing or out-of-scope private resources, and `403` for a missing staff permission or failed CSRF check.
- Use UUIDs for resource IDs, UTC timestamps, millimetres for dimensions, and integer paise for monetary inputs and calculations. Display INR amounts in HTML. Validate normalized inputs, permitted state changes, and resource relationships on every mutation.
- Form errors render HTML with field messages where applicable. Use `422` for invalid fields, `409` for stale quotes or state conflicts, `413` for upload size limits, and `429` for throttled actions. Unexpected failures expose only a safe message and correlation reference. Private pages and responses containing checkout or questionnaire state use `Cache-Control: no-store`.
- List pages accept an optional opaque `cursor` and return a next-page link when more results exist. Use deterministic ordering and bind the cursor to the list's filters.

## Public gallery and discovery

| Method and path | Access and contract |
| --- | --- |
| `GET /` | Public. Renders the home page with links to the gallery and optional discovery. |
| `GET /artworks` | Public. Renders the full published gallery with thumbnails, titles, and INR prices. |
| `GET /artworks/{artwork_id}` | Public for published work. Renders dimensions, price, available photo views and zoom assets, and standard room previews using the front photo and calibrated room data. |
| `GET /discover` | Renders the purpose question with a skip link to `/artworks`. Sign-in policy remains open. |
| `POST /discover/answer` | Submit `flow_state`, `question_id`, and repeated `choice_ids`. Verify current question and allowed selections, then redirect to `/discover/step` or `/discover/results`. Exactly one purpose is required. Genre and style questions may accept multiple choices. |
| `GET /discover/step` | Renders the next question determined by the preceding answer, with a skip link. Missing or expired state offers a restart. Paths stop after at most seven questions. |
| `GET /discover/results` | Renders published artworks ranked by match, with a one-click link to `/artworks`. Pagination preserves the matching context. |

Propose short-lived, integrity-protected questionnaire state tied to the browser session, with no permanent answer record. Revalidate the question path on submission. Exact branches, ranking, and few-match behavior remain open.

## Accounts, onboarding, and listings

| Method and path | Access and contract |
| --- | --- |
| `GET /sign-in`, `GET /sign-up` | Public. Render account entry forms. |
| `POST /sign-in`, `POST /sign-up` | Public with CSRF and rate limits. Submit URL-encoded `email`, `password`, `csrf_token`, and optional `return_to`. Success creates a fresh session and redirects with `303` to a validated local path or `/account`. Invalid input or rejected credentials render HTML with `422`. Throttled requests return `429` and `Retry-After`. |
| `POST /sign-out` | Revoke the current session, clear its cookie, and redirect home. |
| `GET /account` | Signed-in account. Show verification status. Buyer order and seller access will be added with their respective workflows. |
| `POST /account/verification/{channel}/start` | Signed-in account. Channel is `email` or `mobile`. Accept `destination` when setting or changing the contact. Start a time-limited challenge for the normalized value and redirect to the verification form. |
| `GET /account/verification/{channel}` | Signed-in account. Show the verification form and masked destination for the current challenge. |
| `POST /account/verification/{channel}/confirm` | Signed-in account. Accept `challenge_id` and `proof`. Verify purpose, account, destination, and expiry. Redirect to account status on success. |
| `GET /seller/application` | Signed-in account. Render the applicant's own form or application status. |
| `POST /seller/application` | Signed-in account with verified email and mobile. Accept `display_name` and portfolio links or files. Create a pending application and redirect to its status. Return `409` when an active application or approval prevents submission. |
| `GET /seller/artworks`, `GET /seller/artworks/new`, `GET /seller/artworks/{artwork_id}/edit` | Approved seller. Show their own listings, draft form, or edit form. |
| `POST /seller/artworks`, `POST /seller/artworks/{artwork_id}` | Approved seller. Create or edit an owned listing. Accept `title`, `description`, `medium`, `width_mm`, `height_mm`, `price_paise`, genre/style selections, and front/alternate photos when adding or replacing them. Omitted replacement files keep current photos. Redirect to edit. Shipping fee and publication status are controlled through separate actions. |
| `POST /seller/artworks/{artwork_id}/publish` | Approved owner. Verify a complete listing and required media before publishing. Redirect to the listing page. Edits to published listings must preserve those requirements. |

## Checkout and orders

| Method and path | Access and contract |
| --- | --- |
| `GET /checkout` | Signed-in buyer. Accept repeated `artwork_id` values and show selected items and the delivery address form. |
| `POST /checkout/quote` | Signed-in buyer. Submit `artwork_ids` and the delivery address fields. Validate a single artist, availability, and delivery eligibility. Render the item prices, highest shipping fee, total, and an expiring quote bound to the buyer and the submitted details. |
| `POST /orders` | Signed-in buyer. Submit `quote_token` and `checkout_key`. Recheck the quote and create the pending order and claims together. Redirect to order detail. A stale quote returns `409` with a fresh summary to review. |
| `GET /orders`, `GET /orders/{order_id}` | Buyer only. List their orders or render snapshots, payment state, tracking when available, refunds, and problem reports. |
| `POST /orders/{order_id}/payment` | Buyer only. Submit `attempt_key` for a payable order. Create or resume a provider checkout and render or redirect through the provider-supported handoff. If the outcome is pending or unknown, show order status and reconcile before allowing another attempt. |
| `GET /orders/{order_id}/payment/return` | Buyer only. Return to the order detail page and show payment status from the server. Browser return parameters cannot confirm payment. |

Delivery address fields are `recipient_name`, `phone`, `line1`, optional `line2`, `city`, `state`, `postal_code`, and `country_code` (`IN`). The quote covers that address, the item and price snapshots, the distinct artwork IDs, total, and currency. It does not reserve inventory. The server recalculates all amounts, and no payment starts until the buyer has seen the confirmed total.

Scope `checkout_key` to buyer and `attempt_key` to order. Replaying the same key and inputs returns the existing outcome. Reusing a key with different inputs returns `409`. Payment methods, quote and reservation durations, and retry eligibility remain open.

## Support and staff operations

| Method and path | Access and contract |
| --- | --- |
| `GET /orders/{order_id}/reports/new`, `POST /orders/{order_id}/reports` | Buyer only. Show the form or submit `reason` (`damage` or `missing_delivery`), `description`, and optional damage photos. Redirect to the buyer's order. |
| `GET /staff/seller-applications`, `GET /staff/seller-applications/{application_id}` | Seller review permission. List applications or show their details and private portfolio links. |
| `POST /staff/seller-applications/{application_id}/decision` | Seller review permission. Accept `decision` (`approve` or `reject`) and `review_note`. Record the decision and actor. Redirect to application detail. |
| `GET /staff/artworks`, `POST /staff/artworks/{artwork_id}/shipping-fee` | Shipping fee permission. List works or submit non-negative `shipping_fee_paise`. Redirect to the staff list. Existing order snapshots stay fixed. |
| `GET /staff/orders`, `GET /staff/orders/{order_id}` | Staff with fulfillment, support, or refund permissions. Render queue or detail. Scope sensitive fields and actions to the staff member's permission. |
| `POST /staff/orders/{order_id}/pickup` | Fulfillment permission. Record pickup on a paid order. Redirect to staff order detail. |
| `POST /staff/orders/{order_id}/ship` | Fulfillment permission. Require `courier_name` and `tracking_number`. Record shipment and expose tracking to the buyer. Redirect to staff order detail. |
| `POST /staff/orders/{order_id}/deliver` | Fulfillment permission. Accept `courier_delivery_confirmed` as an affirmative staff attestation. Set delivery time server-side and create completed sales once. Redirect to staff order detail. |
| `GET /staff/reports`, `GET /staff/reports/{report_id}` | Support permission. Render queue or evidence and decision history. |
| `POST /staff/reports/{report_id}/resolve` | Support permission. Submit `resolution_note` and record staff actor and resolution time. Redirect to report detail. This action does not issue a refund. |
| `POST /staff/orders/{order_id}/refunds` | Refund permission. Submit `request_key`, `reason`, optional `report_id`, item allocations (`order_item_id` and `amount_paise`) and optional `shipping_paise`. Require a positive refund amount. Shipping-only refunds depend on policy. Validate same-order references and remaining amounts. Persist intent and redirect to order detail with the current refund state. |
| `GET /private-files/{kind}/{file_id}` | Grant access only to the owning applicant or seller-review staff for portfolio files, and the reporting buyer or authorized support staff for evidence. Return the private file or a short-lived authorized URL. |

Reject transitions that would regress shipment state. Repeating a completed delivery has the original outcome and creates no additional sales. Refund keys are scoped to orders, and replays follow the same rules as checkout. An approved refund remains pending until the provider confirms it.

## Provider callbacks and scheduled processing

| Method and path | Authentication and outcome |
| --- | --- |
| `POST /webhooks/payments/{provider}` | Allow only configured providers. Verify signature against the raw body using the provider's contract before accepting the event. Parse event ID, type, provider object reference, and applicable amount and currency. Return `204` after durably recording or processing an accepted event, including duplicates. Return `400` for malformed events, `403` for invalid signatures, and `503` when a valid event cannot be durably accepted. Confirm exact acknowledgement rules during provider integration. |
| `GET /health/ready` | Existing operational endpoint. Returns JSON `{"status":"ready"}` with `200` when the database check succeeds, or `503` with a generic error if unavailable. |

Payment, refund, and settlement callbacks update only matched records and cannot regress a confirmed outcome. Reconciliation handles missing or out-of-order callbacks and unknown provider outcomes. Payout release and reconciliation use scheduled application operations without a public HTTP action. Seller payout timing, policy holds, and provider-specific settlement contracts remain open.

## Review checks

- A visitor sees prices and artwork views, and can skip discovery. Different valid answers lead to different follow-ups, and ranked results link back to the full gallery.
- An artist cannot publish before approval. An approved artist can publish with the required details and buy with the same account.
- A buyer sees shipping and total before payment. A stale quote or taken artwork cannot silently produce a paid order. Replays return the existing order or payment attempt.
- An unrelated buyer cannot read orders, reports, or private attachments. A staff account without refund permission cannot initiate a refund.
- Duplicate callbacks and delivery updates have no duplicate financial effects. Staff can refund one item and partially refund shipping without altering the other items.

Task planning in `TASKS.md` follows acceptance of these contracts. Provider selection, business policy, implementation, and automated contract tests remain future work.
