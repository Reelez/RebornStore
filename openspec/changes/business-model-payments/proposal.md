# Proposal: Business Model & Payment/Commission Flow

## Intent

Define ThriftReborn's revenue model and money flow so buyer, seller, and platform all win. Platform's primary revenue is commission on completed sales. Resolves open product decisions in PRD §5.5 (Pagos) and §14 (Riesgos) before any code is written. (Ref: ThriftReborn_PRD_v1.0.md §5.5, §14, data model `seller_profiles.commission_rate`, `orders.platform_fee/seller_amount`.)

## Scope

### In Scope (Recommended Defaults)
- **Commission model**: flat **10% + $0.25 USD fixed per transaction** as the standard (post-promo) rate. This is the global default applied to every completed sale. Per-seller/per-category/per-campaign overrides are **not** part of the standard model (kept simple), but the schema leaves room for optional future overrides on top of this base (see note below).
- **When cut is taken**: commission computed and snapshotted at **payment capture** (stored on `orders.platform_fee`), but **earned only on `delivered`**. If order cancelled/refunded before delivery, commission is reversed.
- **Fund retention**: seller funds enter `pending` at payment, move to `available` **7 days after `delivered` confirmation** (fraud/chargeback window). No dispute open = auto-release.
- **Gateway fees**: **platform absorbs** Stripe (~2.9%+$0.30) / Yappy fees from its commission (not passed to buyer, not deducted from seller), subject to a **minimum-commission floor** so absorbing the fee never drives platform margin negative on low-price items. Keeps buyer price clean and seller payout = price − commission.
- **Launch incentive**: **0% commission first 3 months** per seller (from their first sale), then switches **directly** to the standard flat rate (10% + $0.25). No gradual/tiered step-up — the rate goes from 0% straight to 10% + $0.25. Gateway fees still absorbed by platform during promo. Per-seller cohort timer, not global calendar.
- **Payout cadence**: **weekly** batch (every Monday) of `available` balance via bank transfer or Yappy; seller may also request manual withdrawal of `available` funds.
- **Refunds/disputes**: full refund before delivery → commission reversed, gateway fee absorbed as loss. Refund after delivery (within hold) → commission reversed pro-rata, funds clawed from `pending`. Post-release dispute → platform-funded refund pool decision.

### Out of Scope
- Subscription/featured-listing/ads revenue (future tier).
- Consignment-specific accounting, multi-currency, tax/ITBMS withholding automation (Fase 2+).
- Actual gateway integration code (separate `payments-integration` change).

## Capabilities

### New Capabilities
- `commission-policy`: flat-rate computation (10% + $0.25 global default) with min-fee floor, launch-incentive lifecycle, fee snapshotting. (Optional per-seller/category/campaign overrides reserved for future, not in standard flow.)
- `fund-ledger`: per-seller balance states (`pending` → `available` → `paid`), 7-day hold, release rules.
- `payout`: weekly batch + manual withdrawal via transfer/Yappy.
- `refund-commission`: reversal/clawback rules tied to order lifecycle and hold window.

### Modified Capabilities
- None (greenfield; no existing specs).

## Approach

Treat money as a **ledger** layered over `orders`/`payments`. Commission is the flat **10% of sale price + $0.25**, computed and snapshotted at capture for auditability; revenue recognition gated on delivery + hold. A `seller_balance` ledger drives weekly payouts. Gateway fees modeled as platform cost so net margin = commission − fees, with a min-fee floor protecting low-value orders. Abstraction layer keeps Stripe/Yappy interchangeable (PRD §14 mitigation).

**Example payout** (sale price $20): commission = 10% × $20 + $0.25 = $2.00 + $0.25 = **$2.25**. Seller payout = $20 − $2.25 = **$17.75**. Platform absorbs the gateway fee (e.g. Stripe ~$0.88) out of its $2.25, netting ~$1.37 before the min-fee floor check. During the 3-month launch promo the seller receives the full **$20** (0% commission, platform still eats the gateway fee).

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `seller_profiles.commission_rate` | Modified | Default = standard flat rate (10% + $0.25); nullable to fall back to global default. Optional override hook for future, unused in standard flow |
| `orders.platform_fee/seller_amount` | Modified | `platform_fee` = 10% × price + $0.25 (or 0 during promo), snapshotted at capture |
| `backend/app/services/commission` | New | Flat-rate computation + min-fee floor + incentive lifecycle |
| `backend/app/models/seller_balance` | New | Ledger: pending/available/paid |
| `backend/app/services/payout` | New | Weekly batch + manual withdrawal |
| Admin panel (Comisiones §5.7) | New | Config global flat rate (10% + $0.25) + min-fee floor; per-seller/category/campaign overrides reserved for future |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Platform absorbs fees → thin margin on low-price items | Med | Set min-fee floor; monitor avg order value; revisit if margin <0 |
| Chargeback after fund release | Med | 7-day hold + reputation gate before raising trust tier |
| Sellers churn when 0% promo ends (jump 0% → 10% + $0.25) | Med | Transparent in-app countdown; flat rate kept low/simple to ease the transition (no tiered ramp by design) |
| Fixed $0.25 disproportionate on very low-price sales | Med | Min-fee floor already covers platform; monitor seller-facing impact on sub-$5 items |
| Yappy fee/structure unknown | High | Abstraction layer; confirm fees with Banco General pre-launch |

## Rollback Plan

Config-driven: revert commission rate / incentive flags via admin without redeploy. Ledger is append-only — reversing a policy means new corrective entries, never deletion (audit trail per PRD §13). If model fails commercially, disable incentive and adjust global rate; no schema rollback needed.

## Dependencies

- Stripe & Yappy fee schedules confirmed (Banco General contact).
- Legal/ASEP review of digital-payment & fund-holding rules in Panama (PRD §14).

## Success Criteria

- [ ] Standard commission computes as 10% × price + $0.25, with min-fee floor enforced.
- [ ] Funds release exactly 7 days post-delivery when no dispute.
- [ ] Weekly payout batch nets price − commission, fees absorbed by platform.
- [ ] 0% incentive auto-expires per seller at 3 months from first sale, switching directly to 10% + $0.25 (no intermediate tiers).
- [ ] Refund before delivery reverses commission; ledger stays balanced and auditable.
