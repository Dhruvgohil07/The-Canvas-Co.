# The Canvas Co. implementation plan

This preliminary milestone outline covers the [approved MVP requirements](REQUIREMENTS.md). The [project sequence](DECISIONS.md#project-sequence) places architecture, database design, and API design before detailed task planning in `TASKS.md`. Dates and staffing are open.

The project owner selected FastAPI, PostgreSQL, and server-rendered pages. The starter uses Jinja for templates and Psycopg for PostgreSQL access. See the [README](../README.md) for local setup and checks.

| Milestone | Scope and dependencies | Exit check |
| --- | --- | --- |
| 1. Project foundation | Evaluate the stack against account verification, image handling, payment and refund workflows, and maintainability. After selection, establish the repository layout and document installation, local development, and checks in the README. Set up the test harness. | A contributor can start the project and run the documented checks from a clean checkout. |
| 2. Artist onboarding and public gallery | Build shared buyer and artist accounts, seller verification and staff approval, required listing fields, and the public INR gallery. Covers SELL-01 through SELL-03 and DISC-01. Full purchase verification for SELL-03 follows in milestone 4. | An unapproved artist cannot publish. An approved artist can publish a complete listing visible to a signed-out visitor. |
| 3. Artwork presentation and discovery | Build zoom and alternate photo views on published listings. Add sample-room previews and the optional questionnaire with adaptive follow-ups, ranked results, and a one-click return to the full gallery. Covers DISC-02 through DISC-04. | Verify room scale against known dimensions, exercise different questionnaire paths, and confirm visitors can skip to the full gallery. |
| 4. Checkout and fulfillment | Add signed-in single-artist checkout, staff-set shipping fees, marketplace payment, order history, and staff-managed shipment status. Covers ORD-01 through ORD-03 and completes SELL-03. Can proceed from milestone 2 while presentation and guided discovery are developed. | Complete a test purchase using an approved artist account. Verify the maximum per-artwork shipping fee, duplicate-purchase protection, and buyer-visible tracking through delivery. |
| 5. Support and seller proceeds | Add order problem reports, optional damage photos, item-level and shipping refunds, completed-sale counts, commission, and payout eligibility. Builds on paid orders and delivery confirmation. Covers SUP-01 through SUP-02 and PAY-01 through PAY-02. | Exercise a multi-artwork order through delivery, a problem report, an item refund with a partial shipping refund, and the applicable sales count and payout rules. |
| 6. Launch readiness | Verify the full buyer, artist, and staff workflows. Confirm quality targets and rehearse pickup, delivery, refunds, and payouts before opening real orders. | Walk through a complete test order with staff and verify the agreed accessibility, performance, privacy, and operational checks. |

## Deferred decisions

Keep the [unresolved questions](REQUIREMENTS.md#unresolved-questions) as the source of truth. The foundation and basic gallery can proceed before the detailed commerce and discovery policies are settled. The following points indicate when those decisions become relevant.

| Before | Decisions needed for that work |
| --- | --- |
| Finalizing artwork presentation and guided discovery | Image limits and room references, questionnaire sign-in, paths and choices, ranking, and few-match behavior. |
| Completing checkout and fulfillment | Payment methods, availability during payment, failed or retried payments, shipping fee policy, and unserviceable addresses. |
| Completing refunds, commission, and payouts | Cancellation and refund policy, escalation, commission allowance and rate, refund effects, payout waiting period, and open reports. |
| Launch readiness review | Accessibility, performance, availability, and traffic targets. Launch date and budget remain open. |

## First work package

With the stack selected, establish the minimum repository setup needed to deliver artist onboarding and the public gallery. Use a complete workflow for the first feature milestone, from seller application through a visible listing. This gives the project a usable catalog that both presentation and checkout can build on.
