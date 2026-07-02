# Proposal: Seller Dashboard — Real Wallet + Purchases/Sales Demo

## Intent

The seller dashboard's Wallet page (`frontend/app/dashboard/wallet/page.tsx`) is 100% hardcoded mock data ($0.00 balance, empty movements, dead "Retirar Saldo" button). Sellers cannot see real money that already moves through the backend (`seller_balances`, `withdrawal_requests`, `seller_ledger_entries` all exist). This erodes demo credibility and hides real earnings. This change makes the Wallet section real (balance, ledger movements, working withdraw) and adds a Purchases/Sales section as an honest UI demo (frontend mock only) so the dashboard tells a complete product story ahead of the orders/products backend.

## Scope

### In Scope
- **Backend — Clerk→user resolver**: add auth-scoped resolution of the internal `users.id` from the Clerk session. Seller-scoped endpoints derive `seller_id` from the authenticated session, NOT from a client-controlled path param.
- **Backend — ledger-list endpoint**: new endpoint listing the authenticated seller's `seller_ledger_entries` (append-only movements) for the Wallet history view.
- **Backend — secure existing payouts**: `GET /payouts/balance/{seller_id}` and `POST /payouts/withdraw` verify the resolved session identity matches the target seller (closes the current raw-UUID auth gap).
- **Frontend — real Wallet**: fetch live balance, render real ledger movements, wire "Retirar Saldo" to `POST /payouts/withdraw` with loading/empty/error states.
- **Frontend — Purchases/Sales section**: new "Compras/Ventas" dashboard section rendering hardcoded placeholder data, clearly labeled as demo UI (no backend).

### Out of Scope
- Products/listings API and reviews/ratings backend (no tables/routers exist).
- Real orders table backing the Purchases/Sales section — it stays frontend mock until an orders API exists.
- DB seed data.

## Capabilities

### New Capabilities
- `seller-identity`: resolve internal `users.id` from Clerk session; authorize seller-scoped requests.
- `seller-ledger-view`: API to list a seller's append-only ledger movements.

### Modified Capabilities
- `payout`: enforce session-based authorization on balance/withdraw endpoints (currently unauthenticated raw path param).

## Approach

Add a reusable auth dependency that maps the Clerk subject to the internal user and yields the current seller. All seller-scoped routes (balance, withdraw, new ledger-list) consume it; the client never dictates `seller_id`. Ledger-list reads `seller_ledger_entries` via the existing ledger service, paginated. Frontend Wallet swaps mocks for real fetches with proper states; Purchases/Sales renders local mock arrays behind a visible "demo" marker so it is never mistaken for live data.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `backend/app/api/payouts.py` | Modified | Session-auth guard; derive seller_id from session |
| `backend/app/api/` (deps/auth) | New | Clerk→internal-user resolver dependency |
| `backend/app/services/ledger.py` | Modified/Consumed | Expose read/list of ledger entries |
| ledger-list route | New | `GET` seller ledger movements (authenticated) |
| `frontend/app/dashboard/wallet/page.tsx` | Modified | Real balance + movements + working withdraw |
| `frontend/app/dashboard/` (purchases/sales) | New | Mock Compras/Ventas UI section |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Clerk→user mapping missing for some users | Med | Fail closed (401/403); no cross-seller data leak |
| Existing balance endpoint already called with raw UUID elsewhere | Med | Grep callers; keep param but authorize against session |
| Demo Purchases/Sales mistaken for real data | Low | Explicit "demo" UI label; no persistence |

## Rollback Plan

Frontend: revert Wallet page to prior mock and remove the Purchases/Sales section (no data migration). Backend: the new resolver and ledger-list route are additive — remove/disable them; the auth guard on payouts can be reverted to the prior behavior. No schema changes, so no DB rollback needed.

## Dependencies

- Clerk session claims available server-side to map subject → `users.id`.
- Existing `seller_balances`, `withdrawal_requests`, `seller_ledger_entries` models and `POST /payouts/withdraw` behavior unchanged.

## Success Criteria

- [ ] Wallet shows the authenticated seller's real balance and ledger movements.
- [ ] "Retirar Saldo" creates a withdrawal via `POST /payouts/withdraw` with success/error feedback.
- [ ] Seller-scoped endpoints reject requests where session identity != target seller.
- [ ] New ledger-list endpoint returns only the authenticated seller's entries.
- [ ] Purchases/Sales section renders demo data, visibly marked as non-live.
