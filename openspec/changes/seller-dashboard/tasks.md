# Tasks: Seller Dashboard — Real Wallet + Purchases/Sales Demo

## Dependencies

**This change DEPENDS ON `business-model-payments`** (`SellerBalance`, `SellerLedgerEntry`, `WithdrawalRequest`, `ledger.py`, `payout.py` services already exist on `main`). No other blocking change.

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~500-650 (1 migration + deps.py + payouts.py rewrite + ledger.py addition + profile.py import dedupe + Wallet page rewrite + PurchasesSales component + placement + backend/frontend tests) |
| 400-line budget risk | Medium |
| Chained PRs recommended | Optional (fits in one PR at the small end; recommend splitting only if review bandwidth is tight) |
| Suggested split (if chained) | PR 1 (identity: migration + deps.py + profile.py dedupe + backend tests) -> PR 2 (payout API rewrite + ledger list service + backend tests) -> PR 3 (frontend: Wallet + PurchasesSales + placement) |
| Delivery strategy | ask-on-risk |
| Chain strategy | stacked-to-main (resolved) |

Decision resolved: 3-way chained split, stacked-to-main. This batch implements Work Unit 1 (PR 1) only.

### Suggested Work Units (if chained)

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | Migration + `deps.py` (`get_clerk_id`, `get_current_seller`) + `profile.py` dedupe + identity unit tests | PR 1 | Base = `main`. No route behavior change yet (payouts.py untouched). |
| 2 | `ledger.py: list_ledger_entries` + `payouts.py` rewrite (`/me/balance`, `/me/ledger`, `/withdraw`) + integration tests (incl. two-seller isolation) | PR 2 | Base = PR 1 (needs `get_current_seller`). Breaking route change ships here. |
| 3 | Frontend: Wallet client-component rewrite + `PurchasesSales.tsx` + placement + frontend tests | PR 3 | Base = PR 2 (needs new routes). Independently reviewable UI diff. |

## Phase 1: Identity Bridge (Backend)

- [x] 1.1 Modify `backend/app/models/user.py`: add `clerk_id: str | None` (`String(128)`, `unique=True`, `index=True`, nullable); alter `email` to nullable — *(design: Decision 1, Resolved Decisions; seller-identity spec)*
- [x] 1.2 Create Alembic migration in `backend/migrations/versions/`: add nullable unique indexed `users.clerk_id`; alter `users.email` to nullable in the same migration — *(design: File Changes, Resolved Decisions)*
- [x] 1.3 Create `backend/app/api/deps.py`: `get_clerk_id(x_clerk_user_id: str | None = Header(None)) -> str` (moved/shared from `profile.py`, raises 401 when header missing); add `get_clerk_name(x_clerk_user_name: str | None = Header(None)) -> str | None` (no failure when absent) — *(seller-identity: Missing Clerk session rejected; design: Resolved Decisions — Full name on lazy-create)*
- [x] 1.4 Add `get_current_seller(clerk_id=Depends(get_clerk_id), clerk_name=Depends(get_clerk_name), session=Depends(get_db)) -> User` to `deps.py`: lookup by `clerk_id`; if found return it; if not found, lazy-create `users` row with `role=SELLER`, `clerk_id=clerk_id`, `email=None`, `full_name=clerk_name` and return it — *(design: Decision 1, Data Flow #1, Resolved Decisions; seller-identity: Valid session resolves to internal user)*
- [x] 1.5 Modify `backend/app/api/profile.py`: import `get_clerk_id` from `deps` instead of a local definition; behavior unchanged — *(design: File Changes — dedupe)*
- [x] 1.6 Write `backend/tests/api/test_deps.py`: existing user resolves by `clerk_id`; missing user is lazily created with `role=SELLER` and `email=None`; missing/absent Clerk header → 401 — *(seller-identity: Valid session resolves, Missing Clerk session rejected; design Testing Strategy row 1)*

## Phase 2: Ledger Read + Payout API Rewrite (Backend)

- [ ] 2.1 Add `list_ledger_entries(session, seller_id, limit: int = 20, offset: int = 0) -> list[SellerLedgerEntry]` to `backend/app/services/ledger.py`: `WHERE seller_id = :seller_id ORDER BY created_at DESC LIMIT :limit OFFSET :offset` — *(seller-ledger-view: List Authenticated Seller's Ledger Entries, Pagination; design: Decision 4)*
- [ ] 2.2 Rewrite `backend/app/api/payouts.py`: replace `GET /balance/{seller_id}` with `GET /me/balance` using `seller: User = Depends(get_current_seller)`, dropping the path param entirely — *(design: Decision 3; payout: Session-Based Authorization; seller-identity: Resolver never trusts client-supplied identity)*
- [ ] 2.3 Add `GET /me/ledger?limit=20&offset=0` to `payouts.py`: calls `list_ledger_entries(session, seller.id, limit, offset)`; response exposes `id, amount, state, entry_type, order_id, created_at` (omit `idempotency_key`); includes pagination metadata — *(seller-ledger-view: full requirement set; design: Interfaces/Contracts)*
- [ ] 2.4 Modify `POST /withdraw` in `payouts.py`: request body becomes `{amount}` only (drop `seller_id`); derive `seller_id` from `get_current_seller`; keep existing 400-on-exceeds-available behavior — *(design: Decision 3, Data Flow #4; payout: Seller withdraws from their own balance)*
- [ ] 2.5 Write `backend/tests/api/test_payouts.py` (integration): `/me/balance` and `/me/ledger` return only the caller's data via two-seller fixture; a second seller's rows never leak; withdraw derives seller from session; over-available amount → 400; unauthenticated request → 401 — *(payout: all scenarios; seller-ledger-view: Ledger request never returns another seller's entries; design Testing Strategy rows 2-3)*
- [ ] 2.6 Write `backend/tests/services/test_ledger_list.py` (unit): `list_ledger_entries` ordering (newest first) and limit/offset paging against seeded entries; empty ledger returns empty list — *(seller-ledger-view: Empty ledger returns empty page, Page beyond available data; design Testing Strategy row 4)*

## Phase 3: Frontend — Real Wallet

- [ ] 3.1 Convert `frontend/app/dashboard/wallet/page.tsx` to a client component (`"use client"`), matching the pattern in `frontend/app/dashboard/edit/page.tsx` — *(design: Decision 5)*
- [ ] 3.2 On mount, fetch `GET /payouts/me/balance` and `GET /payouts/me/ledger` with the `x-clerk-user-id` header (and `x-clerk-user-name`, built from Clerk's `useUser()` `firstName`/`lastName`, sent on every seller-scoped request so a lazy-create captures the real name) — *(seller-dashboard-ui: Wallet loads real data; design: Resolved Decisions — Full name on lazy-create)*
- [ ] 3.3 Render loading state while fetches are in flight, empty state when ledger has zero entries, and error state when either fetch fails (no silent fallback to mocks) — *(seller-dashboard-ui: Wallet handles empty ledger, Wallet handles fetch error)*
- [ ] 3.4 Wire "Retirar Saldo" button to `POST /payouts/withdraw` with `{amount}` body; show success confirmation on 201 and error message on 400/failure; disable the button while a request is pending; refetch balance + ledger after a successful withdrawal — *(seller-dashboard-ui: Successful withdrawal, Failed withdrawal; design: Data Flow #4)*

## Phase 4: Frontend — Purchases/Sales Demo

- [ ] 4.1 Create `frontend/components/dashboard/PurchasesSales.tsx`: static component with hardcoded mock purchase/sale array (no fetch, no `useEffect` network calls), mirroring the location convention of `Sidebar.tsx` — *(design: Decision 6; seller-dashboard-ui: Purchases/Sales Demo Section, Demo section renders without backend calls)*
- [ ] 4.2 Add a visible "Demo" badge/label to `PurchasesSales.tsx`, styled distinctly from the real Wallet data so it cannot be mistaken for live data — *(seller-dashboard-ui: Demo section is visibly marked as non-live)*
- [ ] 4.3 Render `<PurchasesSales />` in `frontend/app/dashboard/purchases/page.tsx` (existing route already present in the dashboard) — *(design: File Changes; seller-dashboard-ui: Purchases/Sales Demo Section)*

## Phase 5: Verification Pass

- [ ] 5.1 Manual/component check: Wallet loading -> success/empty/error states render correctly; withdraw button disabled while pending and re-enabled after refetch — *(design Testing Strategy row 5)*
- [ ] 5.2 Manual/component check: Purchases/Sales renders static data and triggers zero network requests (inspect Network tab or component test) — *(design Testing Strategy row 6)*
- [ ] 5.3 Confirm rollback path is intact: reverting the route change + frontend restores prior mock behavior without touching `seller_ledger_entries`/`seller_balances` data — *(design: Migration / Rollout)*
