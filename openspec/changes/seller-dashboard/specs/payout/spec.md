# Delta for Payout

## ADDED Requirements

### Requirement: Session-Based Authorization on Balance and Withdraw Endpoints

The system MUST verify that the identity resolved via the `seller-identity` auth dependency matches the `seller_id` targeted by `GET /payouts/balance/{seller_id}` and `POST /payouts/withdraw`, and MUST reject the request when they differ. The endpoints MUST NOT trust the raw path/body `seller_id` as the authorization source.

#### Scenario: Seller reads their own balance

- GIVEN an authenticated seller with resolved identity `seller_id = A`
- WHEN they call `GET /payouts/balance/A`
- THEN the system returns their balance

#### Scenario: Seller attempts to read another seller's balance

- GIVEN an authenticated seller with resolved identity `seller_id = A`
- WHEN they call `GET /payouts/balance/B` (a different seller)
- THEN the system rejects the request with 403 Forbidden
- AND does not return seller B's balance

#### Scenario: Seller withdraws from their own balance

- GIVEN an authenticated seller with resolved identity `seller_id = A`
- WHEN they call `POST /payouts/withdraw` targeting seller A
- THEN the system processes the withdrawal per existing Manual Withdrawal behavior

#### Scenario: Seller attempts to withdraw on behalf of another seller

- GIVEN an authenticated seller with resolved identity `seller_id = A`
- WHEN they call `POST /payouts/withdraw` with a body/path targeting seller B
- THEN the system rejects the request with 403 Forbidden
- AND does not modify seller B's ledger or balance

#### Scenario: Unauthenticated request rejected

- GIVEN a request has no valid Clerk session
- WHEN either endpoint is called
- THEN the system rejects the request with 401 Unauthorized
