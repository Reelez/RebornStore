# Design: Seller Dashboard — Real Wallet + Purchases/Sales Demo


## Technical Approach

The Wallet becomes real by wiring the frontend to the existing money backend (`seller_balances`, `seller_ledger_entries`, `POST /payouts/withdraw`) through a new **session-scoped seller identity** layer. Today there is no way to go from a Clerk session to the internal `users.id` that the ledger FKs against, and the payout endpoints trust a client-supplied `seller_id`. This change closes both gaps: a FastAPI dependency `get_current_seller` resolves the Clerk subject to a `users` row (canonical `seller_id`), and every seller-scoped route derives `seller_id` from that dependency — the client never sends it. A thin read/list function over `seller_ledger_entries` powers the movements view. Frontend Wallet swaps mocks for authenticated fetches with loading/empty/error states; the withdraw button POSTs and refreshes. Purchases/Sales is a pure frontend mock component with zero network calls, visibly marked as demo. Fits `backend/app/{models,api,services}` and `frontend/app/dashboard` per existing structure.

## Critical Finding — the identity gap (drives Decision 1)

Reading the actual models revealed the core problem:

- `users` (`app/models/user.py`): `id UUID pk`, `email UNIQUE`, `role`, ... — **no `clerk_id` column**.
- `user_profiles` (`app/models/user_profile.py`): keyed by `clerk_id String pk` — **no FK / link to `users.id`**.
- `seller_ledger_entries.seller_id` and `seller_balances.seller_id` → **FK `users.id`**.
- Existing auth (`app/api/profile.py`) is header-based: `get_clerk_id` reads the `X-Clerk-User-Id` header (no JWT verification). The frontend sends `useAuth().userId` in that header (see `frontend/app/dashboard/edit/page.tsx`).

So the money tables are keyed by `users.id`, but the only identity the app carries end-to-end is the Clerk id, and nothing bridges the two. The resolver MUST establish and persist that bridge.

## Architecture Decisions

| # | Decision | Choice | Alternative rejected | Rationale |
|---|----------|--------|----------------------|-----------|
| 1 | Clerk → internal user bridge | Add nullable `clerk_id UNIQUE` column to `users`; `get_current_seller` looks up by `clerk_id`, **lazily creating** a `users` row (role=SELLER-eligible) on first request if none exists, using Clerk id (+email when available) | (a) Reuse `user_profiles.clerk_id` as the seller key — rejected: ledger FKs `users.id`, not a string clerk_id; (b) hard 401 when no `users` row — rejected: no signup flow populates `users` today, so every real user would 401 | Ledger already requires a `users.id`; lazy-create is the only path that makes the Wallet work for existing Clerk users without a separate backfill/signup story. Fail-closed only when the Clerk id itself is missing |
| 2 | Resolver shape | FastAPI dependency `get_current_seller(clerk_id = Depends(get_clerk_id), session = Depends(get_db)) -> User` in a new `app/api/deps.py`; reuses the existing `get_clerk_id` header extractor | New bespoke auth middleware | Reuse the established header pattern (profile.py) rather than reinvent; keep one place to later swap in real JWT verification |
| 3 | Route shape (proposal open question) | **Drop the client-supplied identifier.** Replace `GET /payouts/balance/{seller_id}` with `GET /payouts/me/balance`; add `GET /payouts/me/ledger`; change `POST /payouts/withdraw` to take only `{amount}` and derive `seller_id` from `get_current_seller` | Keep `/balance/{seller_id}` and authorize `session == path param` | Removing the param eliminates an entire class of mismatch/IDOR bugs — there is nothing to compare, nothing to spoof. No admin/support caller exists today that needs to read another seller's balance; if one appears later it gets its own explicitly-authorized `/admin` route |
| 4 | Ledger-list endpoint | `GET /payouts/me/ledger?limit=&offset=`; service fn `list_ledger_entries(session, seller_id, limit, offset)`; response exposes `id, amount, state, entry_type, order_id, created_at`, newest first | Cursor pagination | No pagination convention exists in this backend yet; limit/offset is the simplest honest default. Expose only display-relevant fields — omit `idempotency_key` (internal) |
| 5 | Frontend fetch pattern | Wallet becomes a **client component** (like `edit/page.tsx`): fetch balance + ledger on mount with the `x-clerk-user-id` header, render loading/empty/error, wire withdraw to POST then refetch | Server component with `auth()` + server-side fetch | The established codebase pattern for backend calls is client-side with the `x-clerk-user-id` header, and withdraw needs client interactivity. One consistent component beats a server/client split for this page |
| 6 | Purchases/Sales | New static component `frontend/components/dashboard/PurchasesSales.tsx` (mirrors `Sidebar.tsx` location), hardcoded arrays, visible "Demo" badge, **zero fetch** | Fetch from a stub endpoint | No orders API exists; an honest, clearly-labeled mock avoids implying live data and needs no backend |

## Data Flow

**1. Resolve current seller (every seller-scoped request)**
```
frontend (x-clerk-user-id: <clerk sub>) ──► get_clerk_id ──► get_current_seller
     SELECT users WHERE clerk_id = :sub
        found  ──► return User
        missing ──► INSERT users(clerk_id, email?) ; return User   (lazy bridge)
        no clerk id ──► 401
     ──► seller_id := user.id   (never from client)
```

**2. Balance read**
```
GET /payouts/me/balance ──► seller = get_current_seller
   session.get(SellerBalance, seller.id)
      none ──► {pending:0, available:0, paid:0}
      row  ──► snapshot values
```

**3. Ledger movements read**
```
GET /payouts/me/ledger?limit&offset ──► seller = get_current_seller
   list_ledger_entries(seller.id, limit, offset)   -- ORDER BY created_at DESC
   ──► [{id, amount, state, entry_type, order_id, created_at}, ...]
```

**4. Withdraw**
```
POST /payouts/withdraw {amount} ──► seller = get_current_seller
   request_withdrawal(session, seller.id, amount)   -- existing service, unchanged
   commit ; status==REJECTED ──► 400 (exceeds available)
   frontend ──► refetch balance + ledger on success
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `backend/app/models/user.py` | Modify | Add `clerk_id: str | None` `String(128)` `unique=True index=True nullable` |
| `backend/app/api/deps.py` | Create | `get_clerk_id` (moved/shared) + `get_current_seller(...) -> User` with lazy-create bridge |
| `backend/app/api/profile.py` | Modify (optional) | Import shared `get_clerk_id` from `deps` to avoid duplication (behavior unchanged) |
| `backend/app/api/payouts.py` | Modify | Replace `/balance/{seller_id}` → `/me/balance`; add `/me/ledger`; withdraw body drops `seller_id`; all use `get_current_seller` |
| `backend/app/services/ledger.py` | Modify | Add `list_ledger_entries(session, seller_id, limit, offset)` read helper (append-only invariant untouched) |
| `backend/migrations/*` | Create | Alembic: add `users.clerk_id` nullable unique column; alter `users.email` to nullable |
| `frontend/app/dashboard/wallet/page.tsx` | Modify | Client component: fetch balance + ledger, render states, wire withdraw |
| `frontend/components/dashboard/PurchasesSales.tsx` | Create | Static demo Compras/Ventas section, "Demo" badge, no fetch |
| `frontend/app/dashboard/purchases/page.tsx` (or Wallet host) | Modify/Create | Render `<PurchasesSales />` |

## Interfaces / Contracts

```
# users (add)
users.clerk_id  VARCHAR(128) UNIQUE NULL   -- bridges Clerk subject → users.id

# GET /payouts/me/balance -> 200
{ pending: Decimal, available: Decimal, paid: Decimal }   -- seller_id no longer echoed/required

# GET /payouts/me/ledger?limit=20&offset=0 -> 200
[ { id: UUID, amount: Decimal, state: "pending|available|paid",
    entry_type: "credit|earn|release|payout|reversal|clawback",
    order_id: UUID | null, created_at: datetime } ]   -- newest first; idempotency_key NOT exposed

# POST /payouts/withdraw -> 201 | 400
request:  { amount: Decimal }                 -- seller_id derived from session
response: { id: UUID, seller_id: UUID, amount: Decimal, status: WithdrawalStatus }
400 when amount exceeds available balance

# service
list_ledger_entries(session, seller_id: UUID, limit: int = 20, offset: int = 0) -> list[SellerLedgerEntry]
get_current_seller(clerk_id=Depends(get_clerk_id), session=Depends(get_db)) -> User
```

## Testing Strategy

| Layer | What | Approach |
|-------|------|----------|
| Unit | `get_current_seller`: existing user resolves; missing user lazily created; missing clerk id → 401 | pytest + test DB |
| Integration | `/me/balance` and `/me/ledger` return only the caller's data; a second seller's rows never leak | two-seller fixture |
| Integration | withdraw derives seller from session; over-available amount → 400; success creates request | pytest + test DB |
| Unit | `list_ledger_entries` ordering (newest first) + limit/offset paging | seeded entries |
| Frontend | Wallet loading/empty/error/success states; withdraw disabled while pending; refetch after success | component test / manual |
| Frontend | Purchases/Sales renders static data, makes zero network calls | inspect / test |

## Migration / Rollout

Single additive Alembic migration adds the nullable, unique `users.clerk_id` column — no data migration, no backfill required (existing users get bridged lazily on first Wallet request). The resolver and `/me/ledger` are additive. The payout route change (`/balance/{seller_id}` → `/me/balance`, withdraw body) is breaking for any existing caller — a grep confirmed only the (mock) Wallet page consumes payouts today, so the frontend change ships in the same PR. Rollback: revert the route change and frontend, drop the `clerk_id` column; the ledger/balances tables are untouched.

## Resolved Decisions (confirmed with user)

- **Lazy-create role**: `role=SELLER`. Reaching a seller-scoped endpoint implies seller intent; no separate onboarding gate required for this change.
- **Email nullability**: `users.email` becomes nullable via the same Alembic migration that adds `clerk_id`. Lazy-create inserts `email=NULL`; no frontend header change needed. Email can be backfilled later (e.g. via a Clerk webhook) in a separate change.
- **Full name on lazy-create**: the Wallet page sends the Clerk display name (from client-side `useUser()`, e.g. `firstName + lastName`) in a new `x-clerk-user-name` header alongside `x-clerk-user-id`. `get_current_seller` reads it via `get_clerk_id`'s sibling extractor and passes it to lazy-create as `full_name`, so a newly-bridged seller shows their real name instead of a blank/generic one. If the header is absent (e.g. name not yet loaded client-side), `full_name` stays `NULL` — no hard failure.

## Open Questions

- [ ] Header-based auth (`x-clerk-user-id`) is **not cryptographically verified** — a caller can spoof any Clerk id. This predates the change and matches the existing profile pattern, so it is kept as-is here, but it should be replaced by real Clerk JWT verification in a dedicated security change. Flagged, not fixed.
