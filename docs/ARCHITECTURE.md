# The Canvas Co. backend architecture

**Phase 4 status — Approved by the project owner.** This design follows the [approved MVP requirements](REQUIREMENTS.md) and [technology decisions](DECISIONS.md). See the [Phase 5 database proposal](DATABASE.md). HTTP contracts follow in Phase 6.

## Application structure

Use one FastAPI application with modules organized by business responsibility. Jinja renders the public gallery, buyer and artist pages, and staff screens. Use browser JavaScript for interactions such as zoom, questionnaire branching, and room previews.

HTTP handlers authenticate requests, validate input, and call the relevant business operation. Business operations enforce permissions and workflow rules and coordinate PostgreSQL transactions. Templates display the results. Browser input, template visibility, and external callbacks never grant permission to change an order or release funds.

```mermaid
flowchart LR
    Browser[Visitor, buyer, artist, or staff browser] --> Web[FastAPI and Jinja]
    Web --> Rules[Business operations]
    Rules --> DB[(PostgreSQL)]
    Rules --> Media[Public artwork and private uploads]
    Rules --> Verify[Email and mobile verification]
    Rules --> Pay[Marketplace payment provider]
    Pay --> Callback[Verified payment callbacks]
    Callback --> Rules
    Jobs[Scheduled processing and reconciliation] --> Rules
```

## Module responsibilities

| Module | Responsibilities and boundaries | MVP coverage |
| --- | --- | --- |
| Identity and seller onboarding | Shared accounts for buying and selling, email and mobile verification, private portfolios, staff approval, and seller publishing permissions. | SELL-01, SELL-03 |
| Catalog and media | Validate listing details and photos, publish approved artists' listings, serve public INR prices, and provide dimensions and photos for zoom, alternate views, and standard room previews. | SELL-02, DISC-01, DISC-04 |
| Guided discovery | Evaluate a short, adaptive questionnaire and rank published artworks using explicit matching rules. Support one purpose per run, multiple genres or styles, and a direct return to the full gallery. | DISC-02, DISC-03 |
| Orders and payments | Enforce single-artist checkout, calculate INR totals and the highest artwork shipping fee, coordinate artwork availability, and record payment outcomes. | ORD-01, ORD-02 |
| Fulfillment | Give staff controls for pickup and shipment records. Require courier name and tracking number before marking an order shipped. Staff mark delivery after checking courier tracking. | ORD-03 |
| Support and refunds | Accept buyer reports and optional private damage photos, let staff record evidence-based decisions, and coordinate artwork-level and shipping refunds with the payment provider. | SUP-01, SUP-02 |
| Seller proceeds | Count completed artworks after confirmed delivery, apply the commission-free allowance, track payable proceeds, and coordinate settlement after the waiting period. | PAY-01, PAY-02 |

Staff screens call the same business operations as the rest of the application. Seller approval, fee changes, fulfillment updates, and refunds each require the corresponding staff permission.

## Critical workflows

### Seller approval and publication

An artist verifies contact details and submits a portfolio for staff review. Approval grants publishing capability on the existing account. Each publish operation checks seller approval, listing ownership, required details, and photo availability. The gallery serves only published listings and their public artwork photos. Seller portfolios remain private.

For room previews, propose a 2D composition using a calibrated wall reference and the artist's front-facing photo and physical dimensions. This makes scale testable using known dimensions. Standard rooms and image limits remain open. Guided discovery can use catalog attributes and explicit ranking rules within the app. Exact question branches, matching rules, and questionnaire sign-in remain open.

### Checkout and payment

1. Verify the signed-in buyer, delivery eligibility, and artwork availability. Read current prices and shipping fees on the server, check that all artworks belong to one artist, and calculate the total in integer paise.
2. Present the item prices, single highest shipping fee, and total before payment. Preserve the agreed amounts for the order so later listing edits do not change what was charged.
3. Use a short PostgreSQL transaction to coordinate availability before payment. Do not keep a database transaction open while waiting on the payment provider. The reservation duration and release rules are open.
4. Confirm payment using verified provider events or reconciliation. Check the provider reference, amount, and currency before updating the order. Repeated or out-of-order events must not create a second sale or regress a confirmed payment. Route uncertain outcomes, including a late successful payment after availability changes, to reconciliation before fulfillment.

### Delivery, refunds, and seller proceeds

The artist packs the artwork. The Canvas Co. manages pickup and delivery, and staff record courier and tracking details. Buyers see tracking on their order page. Staff confirmation of delivery triggers one completed sale per artwork, even if the delivery update is retried.

Staff review problem reports and can issue a refund against an individual artwork along with some or all of the combined shipping charge. Cap cumulative refunds at the original amounts paid for each item and for shipping. Track the payment provider's result separately from staff approval so an uncertain or failed refund can be reconciled.

Seller payout eligibility is calculated from confirmed delivery and the post-delivery waiting period. Track eligibility, submission, and confirmed settlement separately. Retain links to the relevant order items, refunds, and provider references. The exact commission allowance and rate, refund adjustments, and how open reports affect payouts remain deferred.

## Reliability, access, and operations

- **Authoritative records** — PostgreSQL holds marketplace workflow state. The payment provider supplies external payment, refund, and settlement outcomes. Reconcile disagreements before treating a financial operation as complete.
- **Durable processing** — Persist the intent and result of payment, refund, and payout operations. Use retry-safe provider references where supported. A scheduled process can use the same application code and PostgreSQL for due work and reconciliation. Evaluate a separate queue if processing volume warrants it.
- **Browser sessions** — Propose secure cookie-based sessions for the same-origin storefront and staff pages, with CSRF protection on state-changing form requests. Enforce ownership and permissions on the server. Apply rate limits to verification and sign-in.
- **Media access** — Keep public artwork derivatives separate from portfolios and damage evidence. Validate uploads, restrict private file access to the relevant users and staff, and keep private files out of public caches. Use compact gallery images and load larger detail images when needed.
- **Operational visibility** — Record who changed seller approval, shipping, fulfillment, and refunds. Correlate important events with order and provider references while excluding credentials and unnecessary personal information from logs. Check database readiness separately from the state of external providers.
- **Deployment shape** — One application codebase, PostgreSQL, media storage, and a scheduled execution path. Hosting, media delivery, verification, and payment providers remain open. Validate marketplace settlement holds, partial refunds, and reconciliation before choosing a payment provider.

## Architecture review checks

| Scenario | Expected result |
| --- | --- |
| An unapproved artist attempts to publish, or a buyer requests another buyer's order | The server denies access without disclosing private data. |
| Two buyers attempt to pay for the same original | Only one purchase is finalized. Any late or uncertain payment is reconciled. |
| A payment event or delivery update arrives twice | The order transition and completed-sale count each occur only once. |
| Staff refund one artwork and part of shipping | Other artworks remain in the order. Retrying the request cannot over-refund the buyer. |
| A payout request times out after submission | The next attempt reconciles the provider outcome before attempting another transfer. |
| A visitor loads a gallery image and requests a private attachment | The public image loads. The private file remains access-controlled. |

## Handoff after review

- **Phase 5 — Database design.** Define relationships, transaction boundaries, uniqueness and concurrency controls, and the records needed for reconciliation and audit.
- **Phase 6 — API design.** Define browser routes, form and callback contracts, authorization requirements, validation, and error responses.

The [requirements open questions](REQUIREMENTS.md#unresolved-questions) remain the source of truth for unresolved business policy.
