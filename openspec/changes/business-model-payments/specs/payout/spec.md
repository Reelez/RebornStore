# Payout Specification

## Purpose

Defines how seller `available` balances are disbursed: weekly batch payouts and on-demand manual withdrawals, via bank transfer or Yappy.

## Requirements

### Requirement: Weekly Payout Batch

The system SHALL run a payout batch every Monday that disburses each seller's `available` balance via their configured payout method (bank transfer or Yappy).

#### Scenario: Seller included in weekly batch

- GIVEN a seller has a positive `available` balance on Monday
- WHEN the weekly payout batch runs
- THEN the system initiates a disbursement of that balance via the seller's configured method
- AND moves the disbursed amount to `paid` upon success

#### Scenario: Seller with zero available balance skipped

- GIVEN a seller's `available` balance is zero on Monday
- WHEN the weekly payout batch runs
- THEN the system does not initiate a disbursement for that seller

### Requirement: Manual Withdrawal

The system SHALL allow a seller to request a manual withdrawal of their `available` balance at any time, independent of the weekly batch.

#### Scenario: Manual withdrawal request

- GIVEN a seller has a positive `available` balance
- WHEN the seller requests a manual withdrawal
- THEN the system initiates a disbursement of the requested amount (up to the available balance) via the seller's configured method
- AND moves the disbursed amount to `paid` upon success

#### Scenario: Withdrawal exceeds available balance

- GIVEN a seller requests a withdrawal amount greater than their `available` balance
- WHEN the request is validated
- THEN the system rejects the request without modifying the ledger

### Requirement: Payout Method Selection

The system SHALL support bank transfer and Yappy as payout methods, with each seller selecting one as their configured method.

#### Scenario: Payout via configured method

- GIVEN a seller has configured Yappy as their payout method
- WHEN a payout (batch or manual) is disbursed to that seller
- THEN the system routes the disbursement through Yappy

### Requirement: Failed Disbursement Handling

The system SHALL keep funds in `available` (not `paid`) if a disbursement attempt fails, and SHALL retry or flag for manual review.

#### Scenario: Disbursement failure retained in available

- GIVEN a disbursement attempt for a seller fails
- WHEN the payout batch processes the result
- THEN the seller's funds remain in `available`
- AND the failure is flagged for retry or manual review
