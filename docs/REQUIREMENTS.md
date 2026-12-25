# The Canvas Co. MVP requirements

**Approval status — Ready for project owner review.** Confirmed requirements reflect decisions made during discovery. Assumptions, proposed checks, and unresolved questions each have their own section.

See the [project overview](PROJECT_OVERVIEW.md) for objectives, launch scope, roles, MVP features, and future candidates.

## User workflows

1. **Browse and discover** — Open the public gallery or take the optional questionnaire. Choose one shopping purpose, answer follow-ups based on each preceding response, and see the closest matches first. Return to the full gallery in one click. Inspect artwork photos using zoom and alternate angles, or view the piece at scale in a sample room.
2. **Apply and publish** — An individual artist verifies email and mobile, then submits a portfolio. The Canvas Co. staff review and approve the application. The approved artist supplies the required listing details and publishes directly.
3. **Buy and receive** — The buyer chooses one or more works from a single artist and signs in before ordering. Checkout shows the separate shipping fee and full total before payment. The artist packs the work, The Canvas Co. collects it, and staff record tracking details and confirm delivery using the courier's tracking status.
4. **Report and resolve** — The buyer reports damage or a missing delivery from the order page and can attach photos to a damage report. Staff review the evidence and decide the resolution. If approved, a refund can cover an affected artwork and some or all of the combined shipping charge.
5. **Count sales and pay the artist** — Staff marking the order delivered counts each artwork as a completed sale for commission purposes. The seller payout becomes payable after the post-delivery waiting period.

## Confirmed functional requirements and business rules

### Seller onboarding and listings

| ID | Requirement and acceptance criteria |
| --- | --- |
| SELL-01 | Only individual artists selling their own original physical paintings and drawings may publish. Applicants verify their email address and mobile number and submit a portfolio. The Canvas Co. staff review the portfolio and manually approve the seller. An unapproved applicant cannot publish. |
| SELL-02 | Approved artists can publish directly after one-time seller approval. Each listing requires a title, short description, genre or style, medium, physical dimensions, price, a clear front-facing photo, and at least one photo from a different angle. A listing with any required detail missing cannot be published. |
| SELL-03 | An approved artist can purchase artwork using the same account they use to sell. |

### Artwork discovery and presentation

| ID | Requirement and acceptance criteria |
| --- | --- |
| DISC-01 | Visitors can browse the full gallery and see artwork prices in INR without signing in. The marketplace launches in English. |
| DISC-02 | The interactive questionnaire is optional. Buyers can skip it and go straight to the full gallery. Each run starts with one shopping purpose. All purposes receive equal priority. Follow-up questions depend on the answer to the preceding question, and genre or style questions allow multiple selections. Aim for five to seven questions per path, with a maximum of seven. A home shopper and a gift shopper should receive different relevant follow-ups. |
| DISC-03 | After completion, the personalized gallery displays the closest matches first. The full gallery is one click away. |
| DISC-04 | Buyers can zoom in, switch between artwork photos, and view the artwork at scale in standard sample rooms. The marketplace generates the preview from the artist's photo and dimensions. The preview preserves the artwork's proportions and shows its physical size relative to the room. |

### Checkout and order fulfillment

| ID | Requirement and acceptance criteria |
| --- | --- |
| ORD-01 | Buyers must sign in before placing an order. At launch, delivery addresses are within India and payment takes place directly on the marketplace in INR. Buyers can find their orders, shipment details, and problem reports through their account. |
| ORD-02 | Each checkout can contain one or more artworks from a single artist. Staff set a flat shipping fee per artwork across India. For multiple artworks, the highest of their fees is the single combined charge. For example, artworks with shipping fees of ₹300 and ₹500 incur ₹500 in shipping. Show the shipping charge separately and the full order total before payment. |
| ORD-03 | The artist packs the artwork. The Canvas Co. manages pickup and delivery to the buyer. Staff must enter the courier name and tracking number before marking the order as shipped, and buyers can see both in their order details. Staff mark the order as delivered when courier tracking confirms delivery. |

### Support, refunds, and seller proceeds

| ID | Requirement and acceptance criteria |
| --- | --- |
| SUP-01 | The order page includes a **Report a problem** form that sends reports of damaged artwork or missing deliveries to The Canvas Co. Buyers can attach optional photos of artwork and packaging to a damage report. Staff review the evidence and decide the resolution case by case. |
| SUP-02 | Staff can refund an affected artwork in a multi-artwork order while leaving the other artworks in the order. Staff can also refund some or all of the combined shipping fee case by case. |
| PAY-01 | Each artwork counts as one completed sale when staff mark its order as delivered. A delivered order with three artworks counts as three sales. The first three or four completed sales per seller are commission-free, with commission on later sales. |
| PAY-02 | A seller payout becomes payable after a short period following confirmed delivery so the buyer has time to report a problem. |

## Non-functional requirements

The confirmed goals are a simple, accessible experience and realistic artwork presentation with enough detail for buyers to inspect a piece. English is the launch language. Standards and measurable quality targets are open.

### Proposed acceptance checks

These checks are candidates for approval.

| Area | Proposed check |
| --- | --- |
| Usability and accessibility | Verify gallery, questionnaire, checkout, and order support on phone and desktop layouts. Check keyboard navigation, visible focus, accessible form labels, and image descriptions. |
| Image quality and performance | Verify that gallery browsing remains responsive on mobile connections and that zoom reveals meaningful detail. Check artwork previews against known room and artwork dimensions. |
| Purchase integrity | Verify that only one buyer can successfully purchase a one-of-a-kind artwork, including when two buyers attempt checkout simultaneously. |
| Access and privacy | Verify that only authorized staff can approve sellers, set shipping fees, update fulfillment, or issue refunds. Restrict access to private orders, portfolios, and support attachments as appropriate to the role. |
| Operational traceability | Verify that staff can trace payment, fulfillment updates, refunds, and payout decisions to the corresponding order and artwork. |

## Assumptions for review

- The workflow examples assume visitors can start guided discovery without signing in. Public gallery access and sign-in before placing an order are confirmed. The questionnaire's sign-in rule is open.
- Home, workspace, gift, collection, and general browsing are examples for questionnaire design. The final choices and branches are open.

## Unresolved questions

| Area | Decision still needed |
| --- | --- |
| Commercial terms | Choose three or four commission-free sales, set the subsequent commission rate and its calculation basis, and define how refunds affect commission and allowance usage. Define how the allowance applies when a single delivery crosses the threshold. |
| Payouts and support | Decide the payout waiting period, how open reports affect payout, and the cancellation, return, and refund policies and deadlines. Define who can issue refunds and when cases need escalation. |
| Checkout and inventory | Confirm how to handle artwork availability during payment, failed or retried payments, and eligible payment methods. |
| Guided discovery | Confirm whether visitors can take the questionnaire without signing in. Finalize the shopping purposes, question paths, genre and style choices, matching criteria, and what buyers see when few artworks match. |
| Artwork media and delivery operations | Define image quality and upload limits, standard room references, and how staff set flat shipping fees and handle unserviceable addresses. |
| Launch planning | Set a launch date and budget if needed. Confirm launch targets for accessibility, performance, availability, and expected traffic. |
