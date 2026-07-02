# Seller Ledger View Specification

## Purpose

Exposes a read endpoint for the authenticated seller to list their own append-only `seller_ledger_entries`, powering the Wallet movements history. Never exposes another seller's entries.

## Requirements

### Requirement: List Authenticated Seller's Ledger Entries

The system SHALL provide `GET /ledger` (or equivalent) that returns only the `seller_ledger_entries` belonging to the seller resolved via the `seller-identity` auth dependency, ordered by creation date descending, and paginated.

#### Scenario: Seller lists their own ledger entries

- GIVEN an authenticated seller has existing `seller_ledger_entries`
- WHEN the seller requests their ledger list
- THEN the system returns only that seller's entries
- AND orders them by creation date, most recent first

#### Scenario: Ledger request never returns another seller's entries

- GIVEN two sellers each have `seller_ledger_entries`
- WHEN seller A requests their ledger list
- THEN the response contains only seller A's entries
- AND never includes seller B's entries, regardless of any path/query param supplied

#### Scenario: Unauthenticated request rejected

- GIVEN a request has no valid Clerk session
- WHEN the ledger list endpoint is called
- THEN the system rejects the request with 401 Unauthorized

### Requirement: Pagination

The system MUST paginate ledger list results using page/limit (or cursor) parameters with sane defaults and MUST bound the maximum page size.

#### Scenario: Default pagination applied

- GIVEN no pagination params are supplied
- WHEN the seller requests their ledger list
- THEN the system applies a default page size
- AND returns pagination metadata (total or next-cursor) alongside the entries

#### Scenario: Empty ledger returns empty page

- GIVEN an authenticated seller has zero `seller_ledger_entries`
- WHEN the seller requests their ledger list
- THEN the system returns an empty entries array with 200 OK
- AND valid (zeroed) pagination metadata, not an error

#### Scenario: Page beyond available data

- GIVEN a seller has fewer entries than fit on the requested page
- WHEN the seller requests a page number beyond the available data
- THEN the system returns an empty entries array with 200 OK
- AND does not error or wrap around to another page
