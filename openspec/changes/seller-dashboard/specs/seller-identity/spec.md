# Seller Identity Specification

## Purpose

Resolves the authenticated Clerk session into the internal `users.id` and exposes it as a reusable auth dependency for all seller-scoped backend routes. The client MUST NOT be trusted to supply its own `seller_id` — every seller-scoped route derives it from the resolved session.

## Requirements

### Requirement: Clerk Session Resolution

The system MUST resolve the current internal `users.id` from the Clerk session on every seller-scoped request, and MUST make this resolved identity available to route handlers as an auth dependency.

#### Scenario: Valid session resolves to internal user

- GIVEN a request carries a valid Clerk session for a subject mapped to an internal `users.id`
- WHEN a seller-scoped route depends on the resolver
- THEN the system resolves the internal `users.id`
- AND makes it available to the route handler as the authenticated seller

#### Scenario: Missing Clerk session rejected

- GIVEN a request carries no Clerk session (or an invalid/expired one)
- WHEN a seller-scoped route depends on the resolver
- THEN the system rejects the request with 401 Unauthorized
- AND does not execute the route handler

### Requirement: Fail-Closed on Missing Mapping

The system MUST reject requests with 403 Forbidden when a valid Clerk session has no corresponding `users.id` row, and MUST NOT fall back to a default, guessed, or client-supplied identity.

#### Scenario: Clerk user with no mapped internal user

- GIVEN a request carries a valid Clerk session
- AND no `users` row is mapped to that Clerk subject
- WHEN a seller-scoped route depends on the resolver
- THEN the system rejects the request with 403 Forbidden
- AND does not leak any other seller's data

#### Scenario: Resolver never trusts client-supplied identity

- GIVEN a request includes a `seller_id` in the path or body
- WHEN the resolver runs
- THEN the system ignores the client-supplied value for authorization purposes
- AND uses only the session-resolved `users.id` as the authoritative identity
