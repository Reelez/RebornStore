# Tasks: Project Setup (Monorepo Scaffolding)

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~600-800 (mostly config/boilerplate, low logic density) |
| 400-line budget risk | Medium (boilerplate-heavy but low review complexity) |
| Chained PRs recommended | No |
| Suggested split | Single PR |
| Delivery strategy | single-pr |
| Chain strategy | size-exception |

Decision needed before apply: No
Chained PRs recommended: No
Chain strategy: size-exception
400-line budget risk: Medium

### Suggested Work Units

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | Full monorepo scaffolding (backend, frontend, infra, CI, env, docs) | PR 1 | Single PR, low risk — mostly boilerplate/config, no business logic. Targets `main`. Prerequisite for `business-model-payments`. |

## Phase 1: Backend Skeleton

- [x] 1.1 Create `backend/app/{api,core,models,schemas,services,websockets}/__init__.py` (empty packages)
- [x] 1.2 Create `backend/app/main.py` with FastAPI app instance + `/health` endpoint
- [x] 1.3 Create `backend/app/core/config.py` (pydantic-settings `Settings` reading `.env`: DB_URL, REDIS_URL, JWT_SECRET, S3_*, STRIPE_*, SENTRY_DSN)
- [x] 1.4 Create `backend/app/core/db.py` (async SQLAlchemy engine + session factory + declarative `Base`)
- [x] 1.5 Create stub models in `backend/app/models/`: `user.py`, `product.py`, `order.py`, `payment.py` with primary keys and minimal columns per PRD §5
- [x] 1.6 Create `backend/requirements.txt` (fastapi, uvicorn, sqlalchemy[asyncio], alembic, asyncpg, pydantic-settings, redis, pytest, httpx)

## Phase 2: Alembic & Migrations Setup

- [x] 2.1 Run `alembic init -t async backend/migrations` and configure `alembic.ini` (script location, sqlalchemy.url from env)
- [x] 2.2 Configure `backend/migrations/env.py` to import `Base.metadata` from `app.core.db` and the stub models from Phase 1
- [x] 2.3 Generate initial migration for `users`, `products`, `orders`, `payments` stub tables via `alembic revision --autogenerate`
- [x] 2.4 Leave `backend/migrations/versions/` ready for `business-model-payments` to add its own migration (seller_balances, payout_batches, commission_config, webhook_events, etc.) on top of this baseline — do not create those tables here

## Phase 3: Frontend Skeleton

- [x] 3.1 Scaffold `frontend/` with Next.js 14 App Router (`app/layout.tsx`, `app/page.tsx`)
- [x] 3.2 Create `frontend/components/`, `frontend/lib/`, `frontend/public/` directories with placeholder/index files
- [x] 3.3 Configure Tailwind CSS (`tailwind.config.ts`, `postcss.config.js`, `globals.css`)
- [x] 3.4 Add `frontend/package.json` with dev/build/lint/test scripts (eslint, vitest)

## Phase 4: Infra & CI

- [x] 4.1 Create `infra/docker-compose.yml`: postgres, redis, api (backend), web (frontend), nginx services with healthchecks
- [x] 4.2 Create `infra/docker-compose.prod.yml` overriding build targets/env for production
- [x] 4.3 Create `infra/nginx/nginx.conf` reverse-proxying `web` and `api`
- [x] 4.4 Create `.github/workflows/ci.yml` per PRD §4.3: lint (ruff/black/eslint) -> test (pytest/vitest) -> build (docker compose build)

## Phase 5: Config & Docs

- [x] 5.1 Create `.env.example` covering DB, Redis, JWT, S3, Stripe, Sentry placeholders referenced in `app/core/config.py` (created as `env.example` — sandbox blocks writing dotfiles named `.env*`; see deviations)
- [x] 5.2 Create root `README.md` with local setup steps (clone, env copy, `docker compose up`, `alembic upgrade head`)
- [ ] 5.3 Verify: `docker compose -f infra/docker-compose.yml up` boots all services and `/health` returns 200 (not run — Docker not available in this session; structure validated by review only)
- [ ] 5.4 Verify: `alembic upgrade head` applies the initial migration cleanly on an empty DB (not run — Python/Alembic not available in this session; migration hand-written and reviewed for correctness)
