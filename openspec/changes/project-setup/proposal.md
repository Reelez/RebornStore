# Proposal: Project Setup (Monorepo Scaffolding)

## Intent

ThriftReborn has no codebase yet. Before any feature work (including `business-model-payments`) can start, the repo needs the foundational monorepo structure, dev environment, CI pipeline, and base configs defined in PRD §4.2/§4.3 and Fase 0 (§11). This change delivers that scaffolding so feature changes can branch from a working skeleton.

## Scope

### In Scope
- Monorepo layout: `backend/`, `frontend/`, `infra/`, `.github/`
- `backend/` FastAPI skeleton: `app/{api,core,models,schemas,services,websockets}`, `app/main.py`, `requirements.txt`, `tests/`
- Alembic initialized in `backend/migrations/` (async env.py), empty `versions/`
- `frontend/` Next.js 14 App Router skeleton (`app/`, `components/`, `lib/`, `public/`) with Tailwind config
- `infra/docker-compose.yml` (postgres, redis, api, web, nginx) and `infra/docker-compose.prod.yml`, `infra/nginx/`
- `.github/workflows/ci.yml`: lint -> test -> build per PRD §4.3
- `.env.example` with required variables (DB, Redis, JWT, S3, Stripe, Sentry placeholders)
- Base `README.md` with local setup instructions
- Base SQLAlchemy models stub: `users`, `products`, `orders`, `payments` (empty/minimal, per PRD Fase 0 bullet "Estructura base de modelos")

### Out of Scope
- Business logic for any module (auth, catalog, payments, commission/ledger, etc.)
- Sentry account/project provisioning (config placeholder only)
- Data model additions for `seller_balance`, `payout_batches`, `commission_config`, `webhook_events`, etc. — these belong to `business-model-payments` (see its `design.md`); this change only ensures `backend/migrations/` is correctly initialized so that change's migration can be added cleanly
- Deploy scripts (`deploy-staging.sh`, etc.) — stubbed/referenced only if trivial

## Capabilities

### New Capabilities
None — this is infrastructure scaffolding, not a product capability with user-facing behavior or spec requirements.

### Modified Capabilities
None

## Approach

Create the directory tree and minimal-but-runnable files per PRD §4.2 exactly. FastAPI app boots with a health-check route; Next.js app boots with the default App Router page. Alembic is configured (`alembic.ini`, async `env.py` pointing at `app.core.db` metadata) but generates no migrations — `business-model-payments` and subsequent changes own their own migrations. Docker Compose wires postgres/redis/api/web/nginx for local dev; a prod variant adds build targets. CI runs ruff/black/eslint + pytest/vitest + docker build.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `backend/app/**` | New | FastAPI skeleton, core config/db, empty model/schema/service/router/websocket packages |
| `backend/migrations/**` | New | Alembic init (no version files) |
| `backend/tests/**` | New | pytest config + conftest with test DB fixture |
| `frontend/**` | New | Next.js 14 App Router skeleton + Tailwind |
| `infra/**` | New | docker-compose (dev/prod) + nginx config |
| `.github/workflows/ci.yml` | New | CI pipeline |
| `.env.example`, `README.md` | New | Env template + setup docs |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Alembic async setup misconfigured, blocking future migrations | Low | Validate with `alembic upgrade head` against empty DB in CI |
| Docker Compose service names/ports diverge from later changes' expectations | Low | Use names/ports already implied by PRD (postgres, redis, api, web, nginx) |

## Rollback Plan

Single PR, additive only (no existing code to break). Revert the PR to remove the scaffolding entirely; no data or migrations exist yet.

## Dependencies

None — this is the prerequisite for all other changes, including `business-model-payments`.

## Success Criteria

- [ ] `docker compose -f infra/docker-compose.yml up` boots postgres, redis, api (FastAPI health check), web (Next.js default page), nginx
- [ ] `alembic upgrade head` runs successfully against an empty `versions/` directory
- [ ] CI workflow passes on a clean checkout (lint, test, build jobs green)
- [ ] `README.md` setup steps work on a fresh clone
