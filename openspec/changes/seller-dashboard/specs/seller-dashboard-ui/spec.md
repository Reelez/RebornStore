# Seller Dashboard UI Specification

## Purpose

Frontend-facing acceptance criteria for the seller dashboard: the Wallet page becomes real (live balance, ledger movements, working withdraw) and a Purchases/Sales section is added as a clearly-labeled, backend-free demo.

## Requirements

### Requirement: Wallet Shows Real Balance and Movements

The Wallet page MUST fetch and render the authenticated seller's real balance and ledger movements from the backend, with loading, empty, and error states, replacing all hardcoded mock values.

#### Scenario: Wallet loads real data

- GIVEN an authenticated seller has a balance and ledger entries
- WHEN the Wallet page loads
- THEN it fetches balance and ledger data from the backend
- AND renders the real values instead of mock placeholders

#### Scenario: Wallet handles empty ledger

- GIVEN an authenticated seller has zero ledger entries
- WHEN the Wallet page loads
- THEN it renders an empty-state message
- AND does not show mock movements

#### Scenario: Wallet handles fetch error

- GIVEN the balance or ledger request fails
- WHEN the Wallet page loads
- THEN it renders an error state
- AND does not silently fall back to mock data

### Requirement: Working Withdraw Action

The "Retirar Saldo" button MUST call `POST /payouts/withdraw` and reflect success or error feedback to the user.

#### Scenario: Successful withdrawal

- GIVEN an authenticated seller has a positive available balance
- WHEN they submit a withdrawal via "Retirar Saldo"
- THEN the system calls `POST /payouts/withdraw`
- AND shows a success confirmation on completion

#### Scenario: Failed withdrawal

- GIVEN a withdrawal request fails (e.g., exceeds available balance)
- WHEN the seller submits "Retirar Saldo"
- THEN the UI shows an error message
- AND does not optimistically update the balance shown

### Requirement: Purchases/Sales Demo Section

The dashboard MUST render a "Compras/Ventas" section using hardcoded local mock data, visibly marked as a demo, and MUST NOT call any backend endpoint for this section.

#### Scenario: Demo section renders without backend calls

- GIVEN the seller opens the dashboard
- WHEN the Compras/Ventas section renders
- THEN it displays hardcoded mock purchase/sale entries
- AND makes no network request to any orders/purchases backend endpoint (none exists)

#### Scenario: Demo section is visibly marked as non-live

- GIVEN the seller views the Compras/Ventas section
- WHEN the section is rendered
- THEN it displays a visible "demo" label or badge
- AND is not visually indistinguishable from the real Wallet data
