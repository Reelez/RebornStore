# Refund & Commission Reversal Specification

## Purpose

Defines how commission and seller funds are reversed or clawed back across the three refund/dispute timing windows: before delivery, after delivery within the hold, and after release.

## Requirements

### Requirement: Full Refund Before Delivery

The system SHALL fully reverse the snapshotted commission and seller net amount when an order is refunded before delivery confirmation.

#### Scenario: Refund before delivery

- GIVEN an order's payment was captured and `platform_fee` snapshotted
- AND the order has not been confirmed `delivered`
- WHEN the order is fully refunded
- THEN the system reverses the snapshotted commission to zero
- AND removes the seller's net amount from `pending`
- AND records the gateway fee already incurred as a platform loss

### Requirement: Refund After Delivery Within Hold

The system SHALL reverse commission pro-rata and claw back funds from `pending` when a refund occurs after delivery but within the 7-day hold window.

#### Scenario: Refund within hold window

- GIVEN an order is `delivered` and within the 7-day hold
- AND the seller's net amount is still in `pending`
- WHEN a refund is approved for the order
- THEN the system reverses the commission pro-rata to the refunded amount
- AND claws back the corresponding seller net amount from `pending`
- AND records both reversals as append-only ledger entries

### Requirement: Post-Release Dispute

The system SHALL route disputes raised after funds have moved to `available` or `paid` to a platform-funded refund pool decision, without automatically clawing back seller funds.

#### Scenario: Dispute after release

- GIVEN a seller's funds for an order have moved to `available` or `paid`
- WHEN a dispute is raised on that order
- THEN the system MUST NOT automatically deduct from the seller's balance
- AND flags the order for a platform-funded refund pool decision

### Requirement: Ledger Consistency After Reversal

The system SHALL ensure the ledger remains balanced and auditable after any commission reversal or clawback.

#### Scenario: Ledger remains balanced post-reversal

- GIVEN a commission reversal or clawback has been recorded
- WHEN the seller's ledger history is reviewed
- THEN the sum of all entries reflects the corrected net position
- AND every original entry remains visible alongside its corrective entry

### Requirement: Partial Refund Commission Adjustment

The system SHALL prorate commission reversal proportionally to the refunded portion of the order when a partial refund is issued.

#### Scenario: Partial refund within hold

- GIVEN an order is `delivered` and within the 7-day hold
- WHEN a partial refund of 50% of the sale price is approved
- THEN the system reverses 50% of the snapshotted commission
- AND claws back 50% of the seller's net amount from `pending`
