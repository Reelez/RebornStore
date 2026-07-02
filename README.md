# Thrift Reborn

Marketplace de ropa de segunda mano en Panamá. Monorepo con backend FastAPI,
frontend Next.js 14, PostgreSQL, Redis y Nginx, orquestados con Docker Compose.

## Estructura del repositorio

```
thrift-reborn/
├── backend/        # FastAPI (app/{api,core,models,schemas,services,websockets}, migrations, tests)
├── frontend/       # Next.js 14 App Router + Tailwind CSS
├── infra/          # docker-compose (dev/prod) + nginx
├── .github/        # Workflows de CI/CD
├── env.example     # Plantilla de variables de entorno
└── README.md
```

## Requisitos

- Docker y Docker Compose
- (Opcional para desarrollo fuera de contenedores) Python 3.12+ y Node.js 20+

## Setup local

1. Clona el repositorio y entra al directorio raíz.
2. Copia la plantilla de variables de entorno:

   ```bash
   cp env.example .env
   ```

   Ajusta los valores según tu entorno (claves de Stripe/Yappy/S3/Sentry son
   opcionales para levantar el entorno base).

3. Levanta los servicios:

   ```bash
   docker compose -f infra/docker-compose.yml up --build
   ```

   Esto inicia:
   - `postgres` (puerto 5432)
   - `redis` (puerto 6379)
   - `api` (FastAPI, puerto 8000) — healthcheck en `GET /health`
   - `web` (Next.js, puerto 3000)
   - `nginx` (puerto 80) — reverse proxy hacia `web` y `api`

4. Aplica las migraciones de base de datos (con el contenedor `api` corriendo):

   ```bash
   docker compose -f infra/docker-compose.yml exec api alembic upgrade head
   ```

## Desarrollo

### Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Tests:

```bash
pytest --cov=app
```

Lint/format:

```bash
ruff check .
black --check .
```

### Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

Tests y lint:

```bash
npm run test
npm run lint
```

## Migraciones (Alembic)

Las migraciones viven en `backend/migrations/`. El `env.py` está configurado
para usar el motor async de SQLAlchemy y lee `DATABASE_URL` desde la
configuración (`app.core.config.Settings`).

```bash
cd backend
alembic upgrade head
alembic revision --autogenerate -m "descripcion"
```

## Producción

Usa el override de producción junto al compose base:

```bash
docker compose -f infra/docker-compose.yml -f infra/docker-compose.prod.yml up -d --build
```

## CI/CD

El pipeline (`.github/workflows/ci.yml`) ejecuta, en cada PR/push a
`main`/`develop`:

1. Lint backend (ruff + black) y frontend (eslint)
2. Tests backend (pytest) y frontend (vitest)
3. Build de imágenes Docker (`docker compose build`)
