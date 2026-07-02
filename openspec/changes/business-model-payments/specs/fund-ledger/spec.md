# Fund Ledger Specification

## Purpose

Defines the seller balance ledger states, the post-delivery hold window, and the rules for moving funds between `pending`, `available`, and `paid`.

## Requirements

### Requirement: Seller Balance States

The system SHALL maintain each seller's funds in one of three ledger states: `pending`, `available`, or `paid`.

#### Scenario: Funds enter pending at capture

- GIVEN an order's payment is captured
- WHEN the seller's net amount (sale price minus commission) is recorded
- THEN it is added to the seller's `pending` balance

### Requirement: Earning Commission at Delivery

The system SHALL recognize platform commission as earned only when the order is confirmed `delivered`.

#### Scenario: Commission earned on delivery confirmation

- GIVEN an order's payment was captured and `platform_fee` snapshotted
- WHEN the order status transitions to `delivered`
- THEN the system marks the snapshotted commission as earned revenue

### Requirement: 7-Day Fund Hold After Delivery

The system SHALL hold seller funds in `pending` for 7 days after delivery confirmation before they become `available`, absent an open dispute.

#### Scenario: Hold period starts at delivery

- GIVEN an order transitions to `delivered`
- WHEN the seller's net amount is in `pending`
- THEN the system starts a 7-day hold timer from the delivery confirmation timestamp

#### Scenario: Auto-release after hold with no dispute

- GIVEN 7 days have elapsed since delivery confirmation
- AND no dispute is open on the order
- WHEN the hold expiry is evaluated
- THEN the system moves the seller's net amount from `pending` to `available`

#### Scenario: Hold extended by open dispute

- GIVEN a dispute is open on the order before the 7-day hold expires
- WHEN the hold expiry would otherwise trigger
- THEN the system MUST NOT move funds to `available` until the dispute is resolved

### Requirement: Available-to-Paid Transition

The system SHALL move funds from `available` to `paid` only as a result of a successful payout (batch or manual withdrawal).

#### Scenario: Funds marked paid after payout

- GIVEN a seller's funds are in `available`
- WHEN a payout (weekly batch or manual withdrawal) completes successfully
- THEN the system moves the disbursed amount from `available` to `paid`

### Requirement: Append-Only Ledger Audit Trail

The system SHALL record all balance state transitions as append-only ledger entries, never deleting or overwriting prior entries.

#### Scenario: Reversal creates corrective entry

- GIVEN a previously recorded ledger entry must be reversed (e.g., refund)
- WHEN the reversal is processed
- THEN the system adds a new corrective ledger entry
- AND the original entry remains unchanged in the ledger history
