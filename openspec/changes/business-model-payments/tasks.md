# Tasks: Business Model & Payment/Commission Flow

## Dependencies

**This change DEPENDS ON `project-setup` being completed first** (monorepo scaffolding, FastAPI/Next.js skeletons, Alembic init, CI, docker-compose — PRD Fase 0). All PRs below assume that scaffolding already exists on `main`.

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~1100-1400 (5 models + 3 services + scheduler + 2 routers + migrations + tests) |
| 400-line budget risk | High |
| Chained PRs recommended | Yes |
| Suggested split | PR 1 (models/migration) -> PR 2 (commission service) -> PR 3 (ledger service) -> PR 4 (payout + refund + scheduler + API) |
| Delivery strategy | ask-on-risk |
| Chain strategy | stacked-to-main |

Decision needed before apply: No
Chained PRs recommended: Yes
Chain strategy: stacked-to-main
400-line budget risk: High

### Suggested Work Units

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | New models (`seller_balance`, `payout`, `commission_config`) + `orders`/`seller_profile` modifications + Alembic migration | PR 1 | Base = `main` (after `project-setup` merges). Stacked-to-main: merges first. |
| 2 | Commission service (flat rate, floor, incentive lifecycle, snapshot) + unit tests | PR 2 | Base = `main` (after PR 1 merges). Depends on PR 1 models. |
| 3 | Ledger service (credit/earn/release/reverse, hold sweep, idempotency) + invariant tests | PR 3 | Base = `main` (after PR 2 merges). Depends on PR 1, PR 2. |
| 4 | Payout service + refund/dispute reversal logic + APScheduler jobs + API routers + integration tests | PR 4 | Base = `main` (after PR 3 merges). Depends on PR 1-3. |

## Phase 1: Data Model & Migration (PR 1)

- [x] 1.1 Create `backend/app/models/seller_balance.py`: `SellerBalance` (pending/available/paid snapshot) and `SellerLedgerEntry` (append-only, `idempotency_key` UNIQUE, `entry_type` enum)
- [x] 1.2 Create `backend/app/models/payout.py`: `PayoutBatch`, `PayoutBatchItem`, `WithdrawalRequest`
- [x] 1.3 Create `backend/app/models/commission_config.py`: `CommissionConfig` (flat_pct=10.00, fixed_fee=0.25, min_floor, incentive_months=3) and `SellerIncentive` (seller_id, started_at)
- [x] 1.4 Create `backend/app/models/webhook_event.py`: `WebhookEvent` (provider_event_id PK, processed_at) for idempotency dedup
- [x] 1.5 Modify `backend/app/models/order.py`: add `delivered_at`, `available_at`, `gateway_fee`, `platform_fee`, `seller_amount`
- [x] 1.6 Modify `backend/app/models/seller_profile.py`: add nullable `commission_rate` override and `payout_method` enum (bank_transfer, yappy)
- [x] 1.7 Create Alembic migration in `backend/migrations/versions/` for all new tables and column additions
- [x] 1.8 Write `backend/tests/models/test_seller_balance.py`: verify ledger entry append-only constraint and unique `idempotency_key`

## Phase 2: Commission Service (PR 2)

- [x] 2.1 Create `backend/app/services/commission.py`: `compute_commission(session, seller_id, price, config)` implementing flat 10% + $0.25 (commission-policy: Standard Flat Commission Rate)
- [x] 2.2 Add min-floor logic to `commission.py`: apply `min_floor` when flat result is lower (commission-policy: Minimum Commission Floor scenarios)
- [x] 2.3 Add incentive lifecycle to `commission.py`: `is_in_incentive_period`/`ensure_incentive_started` — start timer on first sale, 0% within 3 months, direct switch to standard after (commission-policy: Launch Incentive scenarios)
- [x] 2.4 Add `snapshot_commission(session, order, config)` to `commission.py`: persists `orders.platform_fee`/`seller_amount` at capture, immutable thereafter (commission-policy: Commission Snapshot at Capture)
- [x] 2.5 Write `backend/tests/services/test_commission.py`: table-driven cases for $20 standard ($2.25), floor trigger, incentive boundary (exactly 3 months), per-seller override absent/present

## Phase 3: Ledger Service (PR 3)

- [x] 3.1 Create `backend/app/services/ledger.py`: `credit_pending(session, seller_id, order_id, net_amount, idempotency_key)` — adds `pending` entry on capture (fund-ledger: Funds enter pending at capture)
- [x] 3.2 Add `mark_earned(session, order, now, idempotency_key)` to `ledger.py` — sets `order.available_at = now() + 7d` on `delivered` transition (fund-ledger: Earning Commission at Delivery, Hold period starts)
- [x] 3.3 Add `sweep_holds(session, now, has_open_dispute)` to `ledger.py` — moves `pending` -> `available` for entries past `available_at` with no open dispute (fund-ledger: Auto-release, Hold extended by open dispute)
- [x] 3.4 Add `reverse_entry(session, order, pct=1.0, idempotency_key)` to `ledger.py` — appends corrective entry, never deletes (fund-ledger: Append-Only Audit Trail; refund-commission: Full Refund Before Delivery, Refund After Delivery Within Hold, Partial Refund, Post-Release Dispute)
- [x] 3.5 Add `refresh_seller_balance(session, seller_id)` to `ledger.py` — recomputes `seller_balances` snapshot via `SUM(amount) GROUP BY state`
- [x] 3.6 Write `backend/tests/services/test_ledger.py`: invariant test (balance == sum of entries) after credit/earn/sweep/reverse sequences; idempotency dedup test for duplicate webhook events
- [x] 3.7 Refund window scenarios (before delivery zero-out, within-hold partial prorate, post-release dispute no-auto-deduct) covered within `backend/tests/services/test_ledger.py` (consolidated rather than a separate `test_refund_windows.py` file — see deviation note)

## Phase 4: Payout, Scheduler & API (PR 4)

- [x] 4.1 Create `backend/app/services/payout.py`: `run_weekly_batch()` — disburse all sellers with `available > 0`, skip zero balances (payout: Weekly Payout Batch, Seller with zero balance skipped)
- [x] 4.2 Add `request_withdrawal(session, seller_id, amount)` to `backend/app/services/payout.py` — validate `amount <= available`, reject otherwise (payout: Manual Withdrawal, Withdrawal exceeds balance)
- [x] 4.3 Add `disburse(seller, amount, method)` abstraction to `backend/app/services/payout.py` for bank_transfer/Yappy routing, with failure handling leaving funds `available` (payout: Payout Method Selection, Failed Disbursement Handling)
- [x] 4.4 Create `backend/app/core/scheduler.py`: APScheduler setup with Redis advisory lock; register hourly `sweep_holds()` and Monday `run_weekly_batch()` jobs
- [x] 4.5 Create `backend/app/api/payouts.py`: `GET /payouts/balance/{seller_id}` and `POST /payouts/withdraw` endpoints calling `request_withdrawal`
- [x] 4.6 Create `backend/app/api/refunds.py`: `POST /refunds` and `POST /refunds/dispute` endpoints wired to `ledger.reverse_entry`
- [x] 4.7 Write `backend/tests/services/test_payout.py`: 8 payout spec scenarios (weekly batch, zero-balance skip, manual withdrawal, exceeds-balance rejection, payout method selection, failed disbursement) — covers Phase 4 unit-test scope (consolidated rather than separate integration files — see deviation note)
- [x] 4.8 Failure-retention and skip-zero scenarios covered within `backend/tests/services/test_payout.py` (see 4.7 deviation note)
