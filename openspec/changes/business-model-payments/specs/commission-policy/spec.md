# Commission Policy Specification

## Purpose

Defines how platform commission is computed, snapshotted, and adjusted via the launch incentive lifecycle for every completed sale.

## Requirements

### Requirement: Standard Flat Commission Rate

The system SHALL compute the standard platform commission as 10% of the sale price plus a fixed $0.25 USD per transaction.

#### Scenario: Standard sale commission

- GIVEN a seller is past their launch incentive period
- WHEN an order is captured with sale price $20.00
- THEN the system computes commission as $2.25 (10% × $20 + $0.25)

### Requirement: Minimum Commission Floor

The system SHALL enforce a configurable minimum commission floor so that absorbing gateway fees never results in negative platform margin on an order.

#### Scenario: Low-price order hits floor

- GIVEN the computed flat commission (10% + $0.25) is less than the configured minimum floor
- WHEN commission is computed at capture
- THEN the system applies the minimum floor value as the commission

#### Scenario: Floor not triggered on normal orders

- GIVEN the computed flat commission exceeds the configured minimum floor
- WHEN commission is computed at capture
- THEN the system uses the flat-rate computation without applying the floor

### Requirement: Launch Incentive (0% Commission Period)

The system SHALL apply 0% commission to a seller's orders for 3 months starting from that seller's first completed sale.

#### Scenario: First sale starts incentive timer

- GIVEN a seller has never had a prior sale
- WHEN their first order is captured
- THEN the system records the incentive start date as that capture date
- AND applies 0% commission to this order

#### Scenario: Order within incentive window

- GIVEN a seller's incentive start date is within the last 3 months
- WHEN a new order is captured for that seller
- THEN the system applies 0% commission

#### Scenario: Order after incentive expiry switches directly to standard rate

- GIVEN a seller's incentive start date is more than 3 months in the past
- WHEN a new order is captured for that seller
- THEN the system applies the standard flat rate (10% + $0.25)
- AND the system MUST NOT apply any intermediate/tiered rate

### Requirement: Gateway Fee Absorption

The system SHALL treat gateway fees (Stripe, Yappy) as a platform cost, not deducted from buyer price or seller payout.

#### Scenario: Gateway fee absorbed during standard rate

- GIVEN an order is captured at the standard commission rate
- WHEN the gateway charges its processing fee
- THEN the seller payout equals sale price minus commission, unaffected by the gateway fee
- AND the gateway fee is recorded as a platform cost against the commission

#### Scenario: Gateway fee absorbed during 0% incentive

- GIVEN an order is captured during a seller's 0% incentive period
- WHEN the gateway charges its processing fee
- THEN the seller receives the full sale price
- AND the platform absorbs the gateway fee as a loss

### Requirement: Commission Snapshot at Capture

The system SHALL compute and persist the commission amount on the order record at payment capture time, before the sale is earned.

#### Scenario: Commission snapshotted at capture

- GIVEN a payment is successfully captured for an order
- WHEN the system finalizes the capture
- THEN it persists the computed commission value on `orders.platform_fee`
- AND this value SHALL NOT be recomputed later for the same order, except via explicit reversal/adjustment per refund rules

### Requirement: Per-Seller Override Hook (Reserved)

The system MAY support an optional per-seller commission rate override stored on the seller profile, falling back to the global default when absent.

#### Scenario: No override present

- GIVEN a seller profile has no commission rate override set
- WHEN commission is computed for that seller's order
- THEN the system uses the global standard flat rate (subject to incentive rules)
