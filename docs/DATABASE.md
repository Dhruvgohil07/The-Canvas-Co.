# The Canvas Co. database design

**Phase 5 status — Approved by the project owner.** This logical PostgreSQL schema follows the approved [requirements](REQUIREMENTS.md) and [architecture](ARCHITECTURE.md). See the [Phase 6 API proposal](API.md) for HTTP contracts. Migrations are outside this phase.

## Conventions

- Use UUID primary keys for business records, `timestamptz` for event times, integer millimetres for artwork dimensions, and `bigint` integer paise for money. Store currency as INR on financial records and verify it against provider results. Price and transfer amounts are positive. Shipping and commission may be zero.
- Use foreign keys for ownership and financial relationships, row-level checks for allowed values and amounts, and transactions for cross-row invariants. Statuses below describe the proposed lifecycle. Exact payment provider statuses are mapped to the app's statuses.
- Store media bytes in object storage and store keys and metadata in PostgreSQL. Preserve order and financial history when listings are archived.

## Identity, application, and catalog

| Table | Key fields and relationships |
| --- | --- |
| `accounts` | `id`, unique normalized `email`, optional normalized `mobile`, `email_verified_at`, `mobile_verified_at`, `status`, `created_at`. Contact changes clear verification for the changed value. Staff permission is independent of seller approval. |
| `staff_permissions` | `account_id` → accounts, `permission`. Composite key. Separate permissions for seller review, shipping fees, fulfillment, and refunds. |
| `sessions` | `id`, `account_id` → accounts, unique `token_digest`, `expires_at`, `revoked_at`. Store a digest of the opaque session token. Successful account entry prunes up to 100 rows that expired more than seven days ago, including previously revoked sessions. M2-01 adds `accounts.password_hash` for email/password entry. Verification provider data needs remain open. |
| `identity_throttles` | Window start and bucket form the primary key. An atomic update increments the attempt count up to the configured limit. Entry traffic removes expired windows. |
| `seller_profiles` | `id`, unique `account_id` → accounts, `display_name`. The same account can appear as an order buyer. Publishing checks the current approval. |
| `seller_applications` | `id`, `seller_id` → seller_profiles, `status`, portfolio references, `submitted_at`, `reviewed_by` → accounts, `reviewed_at`, `review_note`. One pending application and at most one current approval per seller. |
| `seller_portfolio_files` | `id`, `application_id` → seller_applications, private `object_key`, `media_type`, `byte_size`. A portfolio can also reference external work. |
| `artworks` | `id`, `seller_id` → seller_profiles, `title`, `description`, `medium`, `width_mm`, `height_mm`, `price_paise`, optional `shipping_fee_paise` until staff set it, `publication_status`, `published_at`. An unset shipping fee prevents checkout. |
| `artwork_tags` | `artwork_id` → artworks, `kind` (genre or style), `value`. Composite key. Use controlled values once the catalog taxonomy is agreed. |
| `artwork_photos` | `id`, `artwork_id` → artworks, `role` (front or alternate), `position`, `object_key`, `media_type`, `byte_size`, pixel dimensions. Unique position per artwork and at most one front photo. |

Publication validates seller approval, all required listing fields, at least one tag, one front photo, and at least one alternate photo in the same operation. Apply the same checks to edits that would invalidate a published listing. Start with versioned app configuration for sample-room calibration and questionnaire definitions. Rank against catalog data. Persisting questionnaire answers is outside this proposal until a retention or resume requirement is agreed.

## Orders, artwork availability, and payments

| Table | Key fields and relationships |
| --- | --- |
| `orders` | `id`, `buyer_account_id` → accounts, `seller_id` → seller_profiles, `status`, delivery address snapshot (name, contact, lines, city, state, postal code, country), `currency`, `items_subtotal_paise`, `shipping_paise`, `total_paise`, `created_at`, `paid_at`. Country is India. Unique client checkout key within a buyer account for safe resubmission. |
| `order_items` | `id`, `order_id` → orders, `artwork_id` → artworks, `seller_id`, `title_snapshot`, `price_paise`, `shipping_fee_paise`. One row per original in an order. Composite foreign keys including `seller_id` enforce that the artwork and order have the same seller. |
| `inventory_claims` | `id`, `order_item_id` → order_items, `artwork_id` matching that item, `status` (reserved, sold, released), `reserved_at`, `expires_at`, `released_at`. Partial unique index on artwork for reserved or sold claims. A released claim remains in history. |
| `payment_attempts` | `id`, `order_id` → orders, `provider`, unique outbound `operation_key`, provider checkout/payment references, `amount_paise`, `currency`, `status`, `finalized_at` when applied to the order, `last_checked_at`. Unique non-null provider payment reference per provider. At most one attempt finalized for an order. |
| `payment_events` | `id`, `provider`, `provider_event_id`, `event_type`, `provider_object_ref`, `received_at`, `processed_at`, `processing_status`. Unique provider and event ID. Retain only the data needed for reconciliation under an agreed retention policy. |

In a short checkout transaction, lock artworks in a stable order, validate listings and shipping fees, and create the order, price snapshots, and claims together. Shipping is the maximum of the item shipping snapshots. The total is subtotal plus shipping under the current MVP rules. An expired timestamp alone does not release a claim. Release must be explicit and coordinated with payment state.

Verify provider events before accepting them. When applying a successful payment, lock the order and relevant claims, verify amount and currency, and finalize the attempt, order, and claims atomically. Record a successful provider charge that cannot be applied as a reconciliation case, including a second charge or a payment after release. It cannot trigger fulfillment. Provider calls run outside database transactions.

## Fulfillment, support, and refunds

| Table | Key fields and relationships |
| --- | --- |
| `shipments` | `id`, unique `order_id` → orders, `status`, `pickup_at`, `courier_name`, `tracking_number`, `shipped_at`, `delivered_at`, `delivery_confirmed_by` → accounts. Proposed one shipment per order. Shipped or delivered requires courier and tracking. Delivered also requires timestamp and actor. |
| `support_reports` | `id`, `order_id` → orders, `reported_by` → accounts, `reason` (damage or missing delivery), `description`, `status`, `created_at`, `resolved_at`, `resolved_by` → accounts, `resolution_note`. The reporter must be the order buyer. |
| `support_attachments` | `id`, `report_id` → support_reports, private `object_key`, `media_type`, `byte_size`, `created_at`. Zero or more optional photos for damage reports. |
| `refunds` | `id`, `order_id`, `payment_attempt_id`, optional `report_id`, `approved_by` → accounts, `reason`, `currency`, `amount_paise`, `status`, unique `operation_key`, provider refund reference, `created_at`, `confirmed_at`. Payment must be the finalized attempt, and any linked report must belong to the same order. |
| `refund_components` | `id`, `refund_id` → refunds, `order_id`, optional `order_item_id`, `kind` (artwork or shipping), `amount_paise`. Artwork requires an item from the same order. Shipping has no item. Components sum to the refund amount. |

Serialize refund approvals on the order. Count pending and indeterminate refund amounts against the remaining item and shipping balances until the provider outcome is known. This protects the limit even when two staff members approve refunds concurrently or the provider response times out. Record staff approval and confirmed money movement separately.

## Completed sales, commission, and payouts

| Table | Key fields and relationships |
| --- | --- |
| `completed_sales` | `id`, unique `order_item_id` → order_items, `seller_id` matching the item, `completed_at`. Insert once when staff confirm delivery. Three delivered items produce three rows. |
| `seller_proceeds` | `id`, unique `completed_sale_id` → completed_sales, `commission_policy_ref`, `allowance_applied`, `commission_paise`, `net_paise`, `eligible_after`, `status`. Record the policy and amounts applied when calculated. Exact policy remains open. |
| `payout_attempts` | `id`, `seller_id` → seller_profiles, `currency`, `amount_paise`, `status`, unique `operation_key`, provider transfer reference, `submitted_at`, `settled_at`. Retain historical attempts and distinguish unknown from definitively failed. |
| `payout_allocations` | `payout_attempt_id` → payout_attempts, `proceeds_id` → seller_proceeds, `amount_paise`, `status`. Composite key. Enforce same seller and at most one active or settled allocation per proceeds record. |
| `audit_events` | `id`, `actor_account_id` when human, `action`, `entity_type`, `entity_id`, `occurred_at`, limited change metadata and correlation reference. Append auditable staff actions and financial state changes. Avoid credentials or raw private evidence. |

Record delivery and completed sales atomically. Serialize commission allocation per seller so concurrent deliveries cannot spend the same allowance slot. At payout submission, lock eligible proceeds and persist the attempt and allocations before calling the provider. Keep indeterminate allocations active until reconciliation confirms the outcome. Refund adjustments and payout holds follow the eventual business policy.

## Read paths, access, and checks

- Index published listings by recency, tags by kind and value, orders by buyer and creation time, and staff queues by status and update time. Index due proceeds by status and eligibility time. Index foreign keys used in order, support, and reconciliation queries.
- Verify ownership before reading private rows or generating private media access. Preserve immutable order prices and financial references. Decide retention and redaction policies for personal data, support attachments, and provider events before launch.
- Verify that two checkouts cannot claim one artwork, a duplicate provider event cannot finalize an order twice, a second successful charge is surfaced for reconciliation, concurrent refunds cannot exceed the paid amounts, and repeated delivery or payout processing cannot double-count sales or transfer funds twice.

## Open decisions and review boundary

The [requirements open questions](REQUIREMENTS.md#unresolved-questions) remain authoritative. Review the proposed one-shipment-per-order model, explicit reservation release, and versioned discovery configuration. Reserve provider-specific fields, retry and expiration rules, commission ordering and thresholds, refund effects, payout timing, and evidence retention for the relevant business or integration decisions. API design follows approval of this proposal.
