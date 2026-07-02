# Design: Business Model & Payment/Commission Flow

## Technical Approach

Money is modeled as an **append-only ledger** (`seller_ledger_entries`) layered over the PRD's `orders`/`payments` tables. Commission is snapshotted on `orders.platform_fee` at capture (commission-policy spec), recognized as earned at `delivered`, and held 7 days before release (fund-ledger spec). A `commission` service computes the flat rate (10% + $0.25) with min-floor and the per-seller 0% incentive lifecycle; a `ledger` service is the source of truth for balances; a `payout` service runs the weekly batch and manual withdrawals; reversals follow the three refund windows (refund-commission spec). Fits `backend/app/{models,schemas,services,api}` per PRD §4.2. The 7-day timer and Monday batch run as APScheduler jobs in the FastAPI process backed by Postgres (Redis lock for single-fire).

## Architecture Decisions

| Decision | Choice | Alternative rejected | Rationale |
|----------|--------|----------------------|-----------|
| Balance source of truth | Append-only `seller_ledger_entries`; balances = `SUM(amount) GROUP BY state` (cached snapshot in `seller_balances`) | Mutable balance columns only | Auditability (PRD §13), reversal = corrective entry never delete (fund-ledger) |
| Commission timing | Snapshot at capture, earn at delivery | Compute at payout | Spec mandates immutable `platform_fee`; protects against price edits |
| 7-day hold timer | DB `available_at` timestamp + periodic APScheduler sweep | Per-order delayed task | Survives restarts; idempotent re-sweep; no lost timers |
| Idempotency | `idempotency_key` UNIQUE on ledger entries + webhook event id dedup table | Rely on order status only | Stripe/Yappy webhooks retry; prevents double-credit |
| Scheduling host | APScheduler in-process + Redis advisory lock | Celery/cron | No extra infra for MVP; lock prevents multi-worker double-run |
| Gateway fee | Stored as cost on order, netted from commission, floor-guarded | Pass to buyer/seller | Spec: platform absorbs; floor protects margin |

## Data Flow (Sequence Diagrams)

**1. Payment capture (commission snapshot)**
```
Gateway ──webhook(captured)──► payments.api ──► commission.compute(seller,price)
   │                                              │ (incentive? floor? → fee)
   │                              orders.platform_fee/seller_amount := snapshot
   └──────────────────────────► ledger.credit(seller, net, state=pending)
                                 idempotency_key = payment_tx_id
```

**2. Delivery confirmation (commission earned, hold starts)**
```
order.api(status=delivered) ──► ledger.mark_earned(order)
                            ──► set entry.available_at = now()+7d
                            ──► emit "hold_started"
```

**3. Hold expiry / release (pending → available)**
```
APScheduler(hourly) ──► ledger.sweep_holds()
   query entries WHERE state=pending AND available_at<=now() AND no_open_dispute
        └──► append corrective entries: pending→available (net per order)
        └──► refresh seller_balances snapshot
```

**4. Weekly payout batch (Mondays)**
```
APScheduler(Mon) + Redis lock ──► payout.run_batch()
   for seller WHERE available_balance>0:
        create payout_batch_item ──► gateway.disburse(method)
            success ──► ledger: available→paid ; item.status=paid
            failure ──► funds stay available ; item.status=failed (retry/flag)
```
Manual withdrawal: same path, single seller, amount ≤ available, on-demand.

**5. Refund / dispute windows**
```
A) Before delivery (pending, not earned):
   refund.api ──► ledger.reverse(order): pending net → 0
              ──► orders.platform_fee → 0 ; record gateway fee as platform loss

B) After delivery, within 7d hold (funds still pending):
   refund.api ──► prorate(refund_pct)
              ──► reverse commission × pct ; claw back net × pct from pending
              ──► append corrective entries (original retained)

C) Post-release (available or paid):
   dispute.api ──► flag order for platform-funded refund pool
               ──► MUST NOT auto-deduct seller balance
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `backend/app/models/seller_balance.py` | Create | `seller_balances` snapshot + `seller_ledger_entries` |
| `backend/app/models/payout.py` | Create | `payout_batches`, `payout_batch_items`, `withdrawal_requests` |
| `backend/app/models/commission_config.py` | Create | Global rate/floor config + `seller_incentive` start date |
| `backend/app/models/order.py` | Modify | Add `delivered_at`, `available_at`, `gateway_fee` |
| `backend/app/models/seller_profile.py` | Modify | `commission_rate` nullable override; add `payout_method` |
| `backend/app/services/commission/*.py` | Create | Flat-rate, floor, incentive lifecycle, snapshot |
| `backend/app/services/ledger/*.py` | Create | credit/earn/release/reverse, hold sweep, dispute guard |
| `backend/app/services/payout/*.py` | Create | weekly batch, manual withdrawal, failure retry |
| `backend/app/core/scheduler.py` | Create | APScheduler jobs + Redis lock |
| `backend/app/api/{payouts,refunds}.py` | Create | withdrawal + refund/dispute endpoints |
| `backend/migrations/*` | Create | Alembic for all new tables/fields |

## Interfaces / Contracts (new tables)

```
seller_ledger_entries
  id UUID pk | seller_id UUID fk | order_id UUID fk nullable
  amount DECIMAL(10,2)            -- signed; +credit / -reversal
  state ENUM(pending,available,paid)
  entry_type ENUM(credit,earn,release,payout,reversal,clawback)
  idempotency_key VARCHAR UNIQUE | created_at TIMESTAMP
  -- append-only; no UPDATE/DELETE

seller_balances            -- derived snapshot (perf/cache)
  seller_id UUID pk | pending DECIMAL | available DECIMAL | paid DECIMAL | updated_at

commission_config          -- single-row, admin-editable
  id | flat_pct DECIMAL(4,2)=10.00 | fixed_fee DECIMAL(10,2)=0.25
  min_floor DECIMAL(10,2) | incentive_months INT=3 | updated_at

seller_incentive
  seller_id UUID pk | started_at TIMESTAMP   -- first sale; expiry=+incentive_months

payout_batches
  id | run_date DATE | status ENUM(running,completed,failed) | total DECIMAL | created_at
payout_batch_items
  id | batch_id fk nullable | seller_id fk | amount DECIMAL
  method ENUM(bank_transfer,yappy) | status ENUM(pending,paid,failed)
  provider_ref VARCHAR | failure_reason TEXT
withdrawal_requests
  id | seller_id fk | amount DECIMAL | status ENUM(requested,paid,rejected,failed) | created_at

webhook_events             -- idempotency dedup
  provider_event_id VARCHAR pk | processed_at TIMESTAMP

orders (add)   delivered_at TIMESTAMP | available_at TIMESTAMP | gateway_fee DECIMAL(10,2)
```

## Testing Strategy

| Layer | What | Approach |
|-------|------|----------|
| Unit | commission math (floor, incentive boundary, proration) | pytest table cases |
| Unit | ledger balance = sum of entries after reversals | property/invariant tests |
| Integration | capture→deliver→sweep→payout lifecycle; 3 refund windows | pytest + test DB |
| Integration | webhook idempotency (duplicate event no double-credit) | replay events |
| E2E | weekly batch disburses available, skips zero, retains on failure | scheduler mock |

## Migration / Rollout

Greenfield — Alembic creates all tables; no data migration. Commission rate, floor, incentive months are config-driven (admin panel §5.7) for rollback without redeploy. Ledger is append-only: policy reversal = corrective entries, never schema rollback.

## Open Questions

- [ ] Yappy disbursement (payout) API availability/fees — confirm with Banco General (PRD §14).
- [ ] Dispute model ownership: does an `open dispute` flag live here or in a separate disputes change? Assumed read-only flag for now.
- [ ] Multi-worker deployment: confirm Redis lock vs Postgres advisory lock for batch single-fire.
