# The Canvas Co. MVP development tasks

**Phase 7 status — Proposed for project owner review.** This plan follows the approved [requirements](REQUIREMENTS.md), [architecture](ARCHITECTURE.md), [database design](DATABASE.md), and [API contracts](API.md). It expands the [milestone outline](IMPLEMENTATION_PLAN.md) into work that can be assigned and verified. Dates and staffing remain open.

## 1. Verify the foundation

The FastAPI starter, Jinja homepage, Psycopg readiness check, local setup instructions, and smoke tests already exist. Build on that foundation.

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| M1-01 | **Completed.** Verify local PostgreSQL, configure Alembic, and add isolated database integration tests. Introduce application schema migrations with the workflows that use them. | Phase 7 approval | The readiness endpoint reaches live PostgreSQL. A test-only revision upgrades and downgrades in an empty isolated schema, and the smoke suite passes without PostgreSQL. |

## 2. Take an artist from application to a public listing

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| M2-01 | **Completed.** Implement account entry, sign-in and sign-out, sessions, CSRF, resource ownership, and staff permissions using the [approved plan](plans/M2-01.md). | M1-01 | Account identity stays stable as permissions change. An expired session, missing CSRF token, or missing staff permission blocks the relevant action. Verify seller approval on that identity in M2-02 and purchasing in M4-03. |
| M2-02 | Add email and mobile verification, seller applications, private portfolios, and staff approval. Use the selected verification and media integrations. | M2-01 | An applicant verifies both contacts and submits a portfolio. Authorized staff can approve them, and unrelated users cannot access the portfolio. |
| M2-03 | Add listing forms, media uploads, validation, and publication for approved artists. | M2-02 | An unapproved artist cannot publish. An approved artist can publish a complete listing with a front photo and an alternate angle. Invalid edits cannot leave a published listing incomplete. |
| M2-04 | Render the public gallery and artwork detail pages with INR prices and pagination. | M2-03 | A signed-out visitor can find the artist's published artwork and see its price. Unpublished artwork remains private. |

Covers **SELL-01, SELL-02, and DISC-01**. M4-03 completes purchase verification for **SELL-03**.

## 3. Add artwork presentation and guided discovery

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| M3-01 | Deliver zoom, alternate photo views, and calibrated sample-room previews. | M2-04 | A buyer can inspect artwork details and switch views. A known artwork size renders at the expected proportions and relative scale in a standard room. |
| M3-02 | Implement the optional branching questionnaire, catalog matching, and ranked gallery. | M2-04 | Each run accepts one purpose and branches based on the preceding answer. Relevant preferences accept multiple choices. Each path ends within seven questions. Buyers can skip or return to the full gallery in one click. |

Covers **DISC-02 through DISC-04**. Once the public gallery is working, this work can proceed independently of checkout.

## 4. Take an order from checkout through delivery

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| M4-01 | Add staff shipping fees, delivery address validation, and buyer-bound checkout quotes. | M2-04 | Checkout accepts artworks from one artist and shows the highest per-artwork fee and the full INR total before payment. Changes to fees or availability require a fresh review. |
| M4-02 | Create pending orders, price snapshots, and artwork claims in PostgreSQL. Implement safe checkout retries and the agreed reservation release rules. | M4-01 | Concurrent checkouts cannot claim the same original. Replaying a checkout submission returns the existing order. Subsequent price changes leave the order snapshot intact. |
| M4-03 | Integrate marketplace payment, verified callbacks, and payment reconciliation. Add buyer order history and payment status. | M4-02 | A signed-in buyer, including an approved artist, completes a test purchase. Wrong amounts and invalid callbacks cannot mark it paid. Duplicate, late, or conflicting payment events produce at most one fulfillment-ready order. |
| M4-04 | Add staff pickup, shipment, and delivery actions, and buyer-visible tracking. Insert completed sales in the delivery transaction. | M4-03 | Staff can record pickup after payment, must enter a courier and tracking number to ship, and can confirm delivery after courier confirmation. A three-artwork delivery creates three completed sales atomically. A retry creates no additional sales. |

Covers **SELL-03** and **ORD-01 through ORD-03**.

## 5. Handle problem reports, refunds, and seller proceeds

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| M5-01 | Add the order-page problem form, optional private damage photos, staff review, and case resolution. | M4-03 | A buyer can report damage without photos and report a missing delivery. Authorized staff can review the evidence and record a resolution. |
| M5-02 | Add staff-approved item and shipping refunds, including provider reconciliation. | M5-01 | Staff can refund an affected item and some or all of shipping. Concurrent and repeated requests cannot exceed paid amounts while pending results are reconciled. |
| M5-03 | Calculate commission-free allowance usage and proceeds from completed-sale records. | M4-04 | Concurrent deliveries respect the same seller's allowance, including an order that crosses the threshold under the agreed rules. |
| M5-04 | Implement waiting periods, policy holds, payout submission, and settlement reconciliation. | M5-02, M5-03 | Proceeds become payable only when the agreed conditions are met. An uncertain provider response is reconciled before another transfer is attempted. |

Covers **SUP-01, SUP-02, PAY-01, and PAY-02**.

## 6. Verify launch readiness

| ID | Task | Depends on | Done when |
| --- | --- | --- | --- |
| M6-01 | Rehearse the buyer, seller, and staff workflows together. Verify accessibility, media performance, private data access, and traceability against agreed targets. | M3-01, M3-02, M4-04, M5-04 | A production-like rehearsal walks through approval, publication, checkout, delivery, a partial refund, and seller settlement. Staff can trace each outcome to the order. Record remaining launch blockers for Phase 9. |

## When open decisions matter

| Before completing | Resolve |
| --- | --- |
| M2-02 and M2-03 | Verification delivery, media storage, and upload limits. |
| M3-01 and M3-02 | Standard room references, questionnaire sign-in, question paths, genres and styles, ranking, and few-match behavior. |
| M4-01 through M4-03 | Flat shipping fee policy, delivery eligibility, payment provider and methods, quote and claim expiry, and payment retry rules. Validate that the provider supports partial refunds and delayed seller settlement before integrating checkout. |
| M5-02 through M5-04 | Cancellation and refund policies, escalation, commission threshold and rate, ordering at the threshold, refund effects on the allowance, payout timing, and holds for open reports. |
| M6-01 | Accessibility, performance, availability, traffic, and privacy retention targets. Launch date and budget remain open. |

The [unresolved requirements](REQUIREMENTS.md#unresolved-questions) remain the source of truth. A deferred decision affects its dependent task and does not prevent independent work from proceeding.

## Development handoff

After approval, start Phase 8 with M1-01, then develop the artist-to-public-listing workflow. Create `PROGRESS.md` in Phase 8 to record completed task IDs, verification results, and blockers. For each task, check the linked contracts, run its tests, and document changes to local setup as needed. Deployment preparation belongs to Phase 9.
