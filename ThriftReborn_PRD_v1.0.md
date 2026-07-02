# Thrift Reborn — Product Requirements Document

> **Versión:** 1.0 — Draft
> **Fecha:** Junio 2026
> **Estado:** En revisión
> **Mercado objetivo:** República de Panamá
> **Modelo de negocio:** Marketplace B2C / C2C
> **Confidencial:** Solo para uso interno del equipo

---

## Tabla de Contenidos

1. [Resumen Ejecutivo](#1-resumen-ejecutivo)
2. [Alcance del Proyecto](#2-alcance-del-proyecto)
3. [Usuarios y Roles](#3-usuarios-y-roles)
4. [Arquitectura Técnica](#4-arquitectura-técnica)
5. [Funcionalidades del Sistema](#5-funcionalidades-del-sistema)
6. [Flujos Principales de Usuario](#6-flujos-principales-de-usuario)
7. [Diseño UI/UX](#7-diseño-uiux)
8. [Integraciones Externas](#8-integraciones-externas)
9. [Seguridad y Privacidad](#9-seguridad-y-privacidad)
10. [Requisitos No Funcionales](#10-requisitos-no-funcionales)
11. [Fases del Proyecto y Roadmap](#11-fases-del-proyecto-y-roadmap)
12. [Modelo de Datos](#12-modelo-de-datos)
13. [Criterios de Aceptación del MVP](#13-criterios-de-aceptación-del-mvp)
14. [Riesgos y Mitigaciones](#14-riesgos-y-mitigaciones)
15. [Glosario](#15-glosario)

---

## 1. Resumen Ejecutivo

Thrift Reborn es un **marketplace de ropa de segunda mano y consignación** enfocado en el mercado panameño. La plataforma conecta vendedores individuales y marcas emergentes con compradores conscientes del estilo y la sostenibilidad, operando bajo un modelo de comisión por venta.

Inspirada en plataformas como [GeekyDrop.com](https://geekydrop.com), la aplicación prioriza facilidad de uso, confianza entre usuarios y pagos locales. El sistema se desplegará inicialmente en entorno local y migrará a infraestructura cloud escalable (AWS / DigitalOcean).

### 1.1 Objetivos del Negocio

- Crear un canal de venta digital propio para Thrift Reborn y vendedores externos
- Ofrecer una experiencia de compra fluida y segura adaptada al consumidor panameño
- Integrar métodos de pago locales (Yappy) junto a procesamiento internacional (Visa/Mastercard)
- Escalar a **100+ vendedores activos** en los primeros 12 meses post-lanzamiento
- Automatizar procesos clave: inventario, notificaciones, reportes y comisiones

### 1.2 Métricas de Éxito (KPIs)

| KPI | Meta — 3 meses | Meta — 12 meses |
|-----|---------------|----------------|
| Vendedores activos | 10 | 100+ |
| Órdenes mensuales | 50 | 800+ |
| GMV mensual (USD) | $1,000 | $20,000+ |
| Tasa de conversión | 1.5% | 3.5% |
| Tiempo de carga página | < 3s | < 2s |
| Uptime de la plataforma | 99% | 99.9% |

---

## 2. Alcance del Proyecto

### 2.1 Dentro del Alcance — MVP

- Registro y autenticación de compradores y vendedores
- Catálogo de productos con filtros, búsqueda y guía de tallas
- Carrito de compras y proceso de checkout
- Integración de pagos: Visa, Mastercard (Stripe / PayU) y Yappy
- Panel de vendedor: gestión de inventario, órdenes y pagos
- Panel de administración: usuarios, comisiones, reportes
- Sistema de chat en tiempo real (comprador ↔ vendedor, soporte ↔ usuario)
- Notificaciones por email y WhatsApp/SMS
- Guía de tallas interactiva por categoría
- Pipeline CI/CD automatizado para despliegue local y cloud

### 2.2 Fuera del Alcance — Fases Futuras

| Funcionalidad | Fase |
|---------------|------|
| App móvil nativa (iOS / Android) | Fase 2 |
| Programa de puntos y referidos | Fase 2 |
| Blog / Lookbook de outfits | Fase 3 |
| Publicación directa en Instagram | Fase 3 |
| Logística integrada (pickup points, couriers) | Fase 3 |
| IA de recomendaciones personalizadas | Fase 4 |

---

## 3. Usuarios y Roles

| Rol | Descripción | Permisos clave |
|-----|-------------|----------------|
| **Comprador** | Usuario registrado que busca y compra productos | Browsing, carrito, checkout, chat, historial de órdenes |
| **Vendedor** | Persona o negocio que publica productos para venta | Gestión de productos, órdenes, ingresos, chat, perfil de tienda |
| **Admin** | Equipo interno de Thrift Reborn | Gestión total: usuarios, comisiones, reportes, configuración |
| **Visitante** | Usuario no registrado | Browsing y búsqueda de catálogo únicamente |

### 3.1 User Personas

#### Persona A — La Compradora Consciente

- **Nombre:** Sofía, 24 años, Ciudad de Panamá
- **Motivación:** Encontrar ropa única y asequible sin dañar el medio ambiente
- **Frustración:** No confiar en vendedores desconocidos online, métodos de pago complicados
- **Necesidad clave:** Ver tallas claras, fotos reales y poder chatear antes de comprar

#### Persona B — La Vendedora Emprendedora

- **Nombre:** Valeria, 30 años, La Chorrera
- **Motivación:** Monetizar su armario y escalar un pequeño negocio de thrift
- **Frustración:** Depender solo de Instagram DMs para vender, cobros complicados
- **Necesidad clave:** Panel simple para subir productos, ver pagos y responder clientes

---

## 4. Arquitectura Técnica

### 4.1 Stack Tecnológico Recomendado

El stack está seleccionado priorizando **escalabilidad, mantenibilidad y automatización de pipelines**.

| Capa | Tecnología | Justificación |
|------|-----------|---------------|
| **Backend API** | Python — FastAPI | Alto rendimiento, async nativo, tipado fuerte, documentación OpenAPI automática |
| **Base de datos** | PostgreSQL | Relacional, robusto para ecommerce, soporte JSON para metadata flexible |
| **ORM / Migrations** | SQLAlchemy + Alembic | Migrations versionadas, fácil de mantener y auditar |
| **Cache / Sessions** | Redis | Carrito de compras, sesiones, rate limiting, pub/sub para chat |
| **Frontend** | Next.js 14 (React) | SSR/SSG para SEO, App Router, fácil deploy en Vercel o CDN |
| **Estilos** | Tailwind CSS | Rápido, consistente, personalizable con brand colors |
| **Chat en tiempo real** | FastAPI WebSockets + Redis Pub/Sub | Liviano, sin servidor dedicado adicional |
| **Almacenamiento de archivos** | AWS S3 / DigitalOcean Spaces | Imágenes de productos, documentos, backups |
| **Pagos** | Stripe + Yappy API | Visa/MC vía Stripe; Yappy vía API de Banco General Panamá |
| **Emails transaccionales** | SendGrid / Resend | Órdenes, alertas, recuperación de contraseña |
| **CI/CD** | GitHub Actions | Tests → Build → Deploy, totalmente automatizado |
| **Dev local** | Docker Compose | PostgreSQL + Redis + API + Frontend en contenedores aislados |
| **Producción** | AWS EC2 / DigitalOcean + Nginx | Escalable, costo controlado, fácil de migrar |

### 4.2 Estructura de Repositorio

```
thrift-reborn/
├── backend/                  # FastAPI
│   ├── app/
│   │   ├── api/              # Routers por módulo (auth, products, orders...)
│   │   ├── core/             # Config, seguridad, dependencias
│   │   ├── models/           # Modelos SQLAlchemy
│   │   ├── schemas/          # Pydantic schemas (request/response)
│   │   ├── services/         # Lógica de negocio
│   │   └── websockets/       # Chat en tiempo real
│   ├── migrations/           # Alembic
│   ├── tests/                # Pytest
│   └── requirements.txt
├── frontend/                 # Next.js 14
│   ├── app/                  # App Router
│   ├── components/
│   ├── lib/
│   └── public/
├── infra/
│   ├── docker-compose.yml    # Dev local
│   ├── docker-compose.prod.yml
│   └── nginx/
├── .github/
│   └── workflows/            # CI/CD pipelines
├── .env.example
└── README.md
```

### 4.3 Pipeline CI/CD

Implementado con **GitHub Actions**, se ejecuta automáticamente en cada pull request y push.

| Etapa | Herramienta | Cuándo se ejecuta |
|-------|------------|-------------------|
| **1. Lint & Format** | Ruff + Black (Python) / ESLint (JS) | Cada PR |
| **2. Tests unitarios** | Pytest (backend) / Vitest (frontend) | Cada PR |
| **3. Build Docker** | Docker | Cada PR al pasar tests |
| **4. Deploy Staging** | Docker Compose en servidor staging | Push a `develop` |
| **5. Deploy Producción** | Docker + Nginx en servidor prod | Push a `main` con aprobación manual |
| **6. Notificación** | Email / Slack | Éxito o fallo de cada etapa |

```yaml
# .github/workflows/ci.yml — estructura básica
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  lint-and-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Lint Python
        run: ruff check backend/ && black --check backend/
      - name: Run tests
        run: pytest backend/tests/ --cov=app --cov-report=xml

  build-and-deploy:
    needs: lint-and-test
    runs-on: ubuntu-latest
    steps:
      - name: Build Docker image
        run: docker compose build
      - name: Deploy to staging
        if: github.ref == 'refs/heads/develop'
        run: ./infra/deploy-staging.sh
```

---

## 5. Funcionalidades del Sistema

### 5.1 Módulo de Autenticación

- Registro con email + contraseña o Google OAuth
- Verificación de email obligatoria para activar cuenta de vendedor
- Recuperación de contraseña por email (token de un solo uso, expira en 1h)
- JWT para sesiones: access token (1h) + refresh token (7d)
- Perfil editable: foto, nombre, bio, ubicación por provincia

### 5.2 Catálogo y Búsqueda

**Categorías:**

```
├── Mujer
│   ├── Blusas y camisas
│   ├── Vestidos
│   ├── Jeans y pantalones
│   ├── Faldas
│   └── Ropa deportiva
├── Hombre
│   ├── Camisetas
│   ├── Pantalones
│   └── Ropa formal
├── Niños
├── Accesorios
├── Zapatos
└── Bolsos y carteras
```

**Filtros disponibles:**

| Filtro | Opciones |
|--------|----------|
| Talla | XS, S, M, L, XL, XXL + numérico |
| Precio | Rango min–max |
| Condición | Nuevo, Muy bueno, Bueno, Aceptable |
| Color | Paleta visual con múltiple selección |
| Marca | Búsqueda libre |
| Provincia | Todas las provincias de Panamá |

**Ordenamiento:** Relevancia · Precio asc/desc · Más recientes · Más vendidos

**Página de producto incluye:**
- Hasta 8 fotos con zoom
- Descripción, talla, condición, medidas exactas de la prenda
- Perfil del vendedor con reputación
- Botón de chat directo con el vendedor
- Productos relacionados del mismo vendedor

### 5.3 Guía de Tallas Interactiva

Accesible desde cada página de producto con el botón **"¿Cuál es mi talla?"**.

- **Tabla de equivalencias** por categoría: XS–XXL, numérico panameño/US/EU/UK
- **Calculadora de talla:** el usuario ingresa sus medidas (pecho, cintura, cadera, largo de pierna) y recibe la talla recomendada
- El vendedor puede añadir las medidas reales de la prenda en la publicación
- Disponible para al menos 4 categorías en el MVP: Mujer, Hombre, Zapatos, Niños

### 5.4 Carrito y Checkout

- Carrito **persistente** en Redis para usuarios no autenticados, migra a BD al iniciar sesión
- Soporte **multi-vendedor** en un solo carrito (genera órdenes separadas por vendedor al hacer checkout)
- Resumen de orden: subtotal por vendedor, comisión de plataforma, envío estimado, total
- Dirección de entrega: provincia, distrito, corregimiento, instrucciones de entrega
- Confirmación automática por email al comprador y al vendedor

### 5.5 Pagos

| Método | Proveedor | Moneda | Notas |
|--------|-----------|--------|-------|
| Visa / Mastercard | Stripe o PayU Latam | USD | Tokenización PCI-DSS, 3D Secure, soporte de reembolsos |
| Yappy | API Banco General Panamá | USD (Balboas) | QR dinámico o pago por número, confirmación vía webhook |
| Transferencia bancaria | Manual | USD | Confirmación manual por admin — Fase 1 como fallback |

**Modelo de comisiones:**
- Plataforma retiene 10–15% del valor de venta (configurable por admin por categoría o vendedor)
- Pago a vendedores: semanal vía transferencia o Yappy
- Historial de pagos descargable en CSV y PDF desde el panel del vendedor

### 5.6 Panel del Vendedor

| Sección | Funcionalidades |
|---------|----------------|
| **Dashboard** | Ventas del mes, órdenes pendientes, balance disponible, visitas al perfil |
| **Productos** | Crear, editar, pausar, eliminar, duplicar producto |
| **Inventario** | Stock por variante (talla/color), alertas de stock bajo, SKU |
| **Órdenes** | Ver estado, marcar como enviado, subir número de tracking |
| **Pagos** | Balance disponible, historial, solicitar retiro |
| **Reportes** | Ventas por período, productos más vendidos, tasa de conversión |
| **Perfil de tienda** | Banner, logo, descripción, políticas de devolución propias, redes sociales |

### 5.7 Panel de Administración

| Sección | Funcionalidades |
|---------|----------------|
| **Usuarios** | Ver, suspender, verificar, ver historial de actividad |
| **Productos** | Revisión y aprobación (configurable), reportes de contenido |
| **Comisiones** | Configurar % por categoría, vendedor o campaña |
| **Reportes globales** | GMV, órdenes, usuarios activos, métodos de pago más usados |
| **Contenido** | Gestión de banners, categorías destacadas, productos en homepage |
| **Auditoría** | Log de acciones críticas: pagos, cambios de rol, eliminaciones |

### 5.8 Chat en Tiempo Real

- **Comprador ↔ Vendedor:** se inicia directamente desde la página del producto
- **Usuario ↔ Soporte:** botón de ayuda flotante disponible en toda la plataforma
- Notificaciones de mensajes nuevos en tiempo real via WebSocket (sin recargar)
- Historial de conversaciones persistente almacenado en PostgreSQL
- **Restricciones de seguridad:** el sistema detecta y bloquea compartir links externos o datos de pago fuera de la plataforma

---

## 6. Flujos Principales de Usuario

### 6.1 Flujo de Compra

```
Visitante navega catálogo
        ↓
Aplica filtros (talla, precio, condición)
        ↓
Abre página de producto (PDP)
        ↓
Consulta guía de tallas  ←→  Chat con vendedor (opcional)
        ↓
Agrega al carrito
        ↓
Inicia checkout → Login / Registro si no tiene cuenta
        ↓
Ingresa dirección de entrega
        ↓
Selecciona método de pago (Yappy / Tarjeta)
        ↓
Confirma orden → Pago procesado
        ↓
Email de confirmación → Comprador y Vendedor notificados
        ↓
Vendedor marca como enviado → Comprador recibe tracking
        ↓
Comprador confirma recepción → Puede dejar reseña
```

| Paso | Acción del usuario | Respuesta del sistema |
|------|-------------------|----------------------|
| 1 | Navega o busca un producto | Devuelve resultados filtrados y ordenados |
| 2 | Abre la página del producto | Carga fotos, descripción, talla, vendedor |
| 3 | Consulta la guía de tallas | Muestra tabla o calculadora interactiva |
| 4 | Agrega al carrito | Guarda en Redis, actualiza contador del carrito |
| 5 | Procede al checkout | Solicita dirección y método de pago |
| 6 | Paga con Yappy / Tarjeta | Procesa pago, genera orden, notifica |
| 7 | Recibe confirmación | Email con detalle, número de orden y estado |
| 8 | Recibe el producto | Marca como recibido, puede dejar reseña |

### 6.2 Flujo de Publicación de Producto

| Paso | Acción del vendedor | Sistema |
|------|--------------------|---------| 
| 1 | Accede a "Nuevo producto" | Formulario multi-paso con progreso visible |
| 2 | Sube hasta 8 fotos | Comprime, sube a S3, genera thumbnails |
| 3 | Completa: título, descripción, categoría, talla, condición, precio | Validación en tiempo real |
| 4 | Agrega medidas exactas de la prenda (opcional) | Vincula con la guía de tallas |
| 5 | Define stock y variantes (talla/color) | Crea variantes en BD |
| 6 | Publica o guarda como borrador | Producto visible en catálogo o en lista privada |

### 6.3 Flujo de Pago con Yappy

```
Comprador selecciona "Pagar con Yappy"
        ↓
Sistema genera QR dinámico vía API Banco General
        ↓
Comprador escanea QR con app Yappy
        ↓
Yappy envía webhook de confirmación al backend
        ↓
Backend actualiza estado de orden a "pagado"
        ↓
Notificaciones enviadas a comprador y vendedor
```

---

## 7. Diseño UI/UX

### 7.1 Identidad Visual — Thrift Reborn

| Elemento | Especificación | Uso |
|----------|---------------|-----|
| **Color primario** | `#2D6A4F` — Sage Green | Header, botones primarios, acentos de marca |
| **Color secundario** | `#7C5C3E` — Warm Brown | Subtítulos, íconos secundarios |
| **Color acento** | `#D4A853` — Golden Amber | CTAs destacados, badges de oferta |
| **Fondo base** | `#F4ECD8` — Warm Cream | Background de secciones, tarjetas |
| **Texto principal** | `#1A1A1A` — Near Black | Cuerpo de texto, títulos de producto |
| **Tipografía títulos** | Playfair Display / Fraunces | H1–H3, nombre de tienda, hero |
| **Tipografía cuerpo** | Inter / DM Sans | Párrafos, labels, precios, UI |
| **Border radius** | 12px base / 20px cards | Estilo suave y moderno |
| **Sombra base** | `0 4px 16px rgba(0,0,0,0.08)` | Tarjetas de producto, dropdowns |

### 7.2 Páginas Clave

| Página | Componentes principales |
|--------|------------------------|
| **Homepage** | Hero banner + categorías destacadas + productos en tendencia + vendedores destacados + CTA para vender |
| **PLP (Catálogo)** | Grid 2–4 columnas, filtros laterales (desktop) / drawer (móvil), paginación infinita, contador de resultados |
| **PDP (Producto)** | Galería con zoom, info completa, guía de tallas, botón de compra sticky en móvil, perfil del vendedor, productos relacionados |
| **Checkout** | 3 pasos con progress bar: Carrito → Dirección → Pago |
| **Dashboard Vendedor** | Sidebar + métricas del día + tabla de órdenes recientes + acciones rápidas |
| **Chat** | Lista de conversaciones + ventana de mensajes + estado en línea del interlocutor |

### 7.3 Responsive y Accesibilidad

**Breakpoints (Tailwind):**

| Breakpoint | Ancho | Comportamiento |
|-----------|-------|---------------|
| `sm` | 640px | 2 columnas en catálogo |
| `md` | 768px | Filtros en sidebar colapsable |
| `lg` | 1024px | Layout completo desktop |
| `xl` | 1280px | Catálogo 4 columnas |

**Accesibilidad:**
- Contraste mínimo WCAG AA en todos los textos
- Botón de compra siempre visible en móvil (sticky bottom bar)
- Imágenes con `alt` text descriptivo
- Formularios con `<label>` visible y mensajes de error claros
- Soporte para navegación por teclado
- Modo oscuro — Fase 2

---

## 8. Integraciones Externas

| Servicio | Propósito | Prioridad |
|----------|-----------|-----------|
| **Stripe** | Procesamiento Visa / Mastercard | MVP |
| **Yappy — Banco General API** | Pagos locales panameños con QR dinámico | MVP |
| **AWS S3 / DigitalOcean Spaces** | Almacenamiento de imágenes de productos | MVP |
| **SendGrid / Resend** | Emails transaccionales (órdenes, alertas, bienvenida) | MVP |
| **Google Analytics 4** | Analytics de tráfico y conversión | MVP |
| **Sentry** | Monitoreo de errores en producción | MVP |
| **Cloudflare** | CDN, protección DDoS, SSL gratuito | MVP |
| **Twilio / WhatsApp Business API** | Notificaciones por SMS y WhatsApp | Fase 2 |

---

## 9. Seguridad y Privacidad

- **HTTPS obligatorio** en todas las rutas (SSL vía Let's Encrypt + Cloudflare)
- Datos de tarjeta **nunca almacenados** en el sistema — Stripe tokeniza con cumplimiento PCI-DSS
- Contraseñas con hashing **bcrypt** (cost factor 12)
- **Rate limiting** en endpoints de login y pagos (Redis, max 5 intentos/min)
- Validación y sanitización de inputs en backend con **Pydantic**
- **CORS** configurado estrictamente (solo dominios propios en producción)
- **Logs de auditoría** para acciones críticas: pagos, cambios de rol, eliminaciones
- Backups automáticos de BD cada **24 horas** (AWS S3 / DO Spaces, retención 30 días)
- Variables de entorno gestionadas con `.env` en local y **AWS Secrets Manager** en producción
- **Política de privacidad:** consentimiento de cookies, derecho al olvido, protección de datos de menores

---

## 10. Requisitos No Funcionales

| Categoría | Requisito | Métrica objetivo |
|-----------|-----------|-----------------|
| **Performance** | Largest Contentful Paint (LCP) del catálogo | < 2.5s |
| **Performance** | Time to First Byte (TTFB) | < 200ms |
| **Escalabilidad** | Usuarios concurrentes sin degradación | 500+ (MVP) → 5,000+ (escala) |
| **Disponibilidad** | Uptime mensual en producción | 99.5% (MVP) → 99.9% (escala) |
| **Disponibilidad** | Tiempo de recuperación ante fallo (RTO) | < 30 minutos |
| **Datos** | Backup automático de base de datos | Cada 24h, retención 30 días |
| **SEO** | Páginas de producto con Server-Side Rendering | 100% indexables por Google |
| **Pagos** | Tiempo máximo de confirmación de pago | < 5 segundos |
| **Testing** | Cobertura de tests en módulos críticos | > 80% (auth, pagos, órdenes) |

---

## 11. Fases del Proyecto y Roadmap

### Visión general

```
[Fase 0]        [Fase 1]         [Fase 2]          [Fase 3]         [Fase 4]
 Setup           MVP Core         Marketplace        Optimización      Escala
 2 semanas       8 semanas        Completo           4 semanas         Continuo
                                  6 semanas
```

### Fase 0 — Setup Técnico (2 semanas)

- [ ] Inicializar monorepo: `/backend` + `/frontend` + `/infra`
- [ ] Configurar Docker Compose: postgres + redis + api + web + nginx
- [ ] Crear GitHub Actions: lint → test → build (en cada PR)
- [ ] Configurar Alembic para migrations de BD
- [ ] Estructura base de modelos: users, products, orders, payments
- [ ] Documentación en `README.md` con instrucciones de setup local
- [ ] Definir variables de entorno y estructura de `.env.example`
- [ ] Configurar Sentry para monitoreo desde el día 1

### Fase 1 — MVP Core (8 semanas)

- [ ] Módulo de autenticación completo (JWT, Google OAuth, email verification)
- [ ] CRUD de productos con upload de imágenes a S3
- [ ] Catálogo con filtros básicos y búsqueda
- [ ] Carrito persistente con Redis
- [ ] Checkout multi-vendedor
- [ ] Integración Stripe (Visa/Mastercard) con webhooks
- [ ] Integración Yappy con QR dinámico y webhooks
- [ ] Panel del vendedor — versión básica
- [ ] Notificaciones por email (SendGrid)
- [ ] Deploy en servidor de staging

### Fase 2 — Marketplace Completo (6 semanas)

- [ ] Chat en tiempo real (WebSocket + Redis Pub/Sub)
- [ ] Guía de tallas interactiva con calculadora
- [ ] Panel de administración completo
- [ ] Reportes y dashboards (vendedor y admin)
- [ ] Sistema de reseñas y reputación de vendedores
- [ ] Notificaciones WhatsApp (Twilio)
- [ ] Perfil de tienda del vendedor personalizable
- [ ] Deploy en producción con dominio propio + SSL

### Fase 3 — Optimización (4 semanas)

- [ ] SEO avanzado: sitemap, structured data, Open Graph
- [ ] Performance tuning: índices BD, caching agresivo, CDN para imágenes
- [ ] Búsqueda mejorada (Elasticsearch o PostgreSQL FTS avanzado)
- [ ] A/B testing en páginas clave
- [ ] Google Analytics 4 con eventos personalizados

### Fase 4 — Escala (Continuo)

- App móvil nativa (React Native)
- Programa de puntos y referidos
- IA de recomendaciones personalizadas
- Logística integrada con couriers locales
- Blog / Lookbook de outfits
- Publicación automática en Instagram

---

## 12. Modelo de Datos

### Diagrama de entidades principales

```
users
  ├── seller_profiles (1:1)
  ├── orders (1:N) — como comprador
  └── chat_rooms (1:N)

seller_profiles
  └── products (1:N)

products
  ├── product_images (1:N)
  ├── product_variants (1:N)
  └── category (N:1)

categories
  ├── parent_category (N:1, árbol)
  └── size_guide (1:1)

orders
  ├── order_items (1:N)
  └── payments (1:N)

order_items
  └── product_variant (N:1)

chat_rooms
  └── chat_messages (1:N)
```

### Definición de tablas

#### `users`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `email` | VARCHAR(255) | Único, requerido |
| `password_hash` | VARCHAR | bcrypt hash |
| `role` | ENUM | `buyer`, `seller`, `admin` |
| `is_verified` | BOOLEAN | Verificación por email |
| `full_name` | VARCHAR(100) | Nombre completo |
| `phone` | VARCHAR(20) | Para Yappy |
| `avatar_url` | TEXT | Foto de perfil (S3) |
| `province` | VARCHAR(50) | Provincia en Panamá |
| `created_at` | TIMESTAMP | Auto |

#### `seller_profiles`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `user_id` | UUID FK | Referencia a users |
| `store_name` | VARCHAR(100) | Nombre de la tienda |
| `bio` | TEXT | Descripción de la tienda |
| `banner_url` | TEXT | Banner (S3) |
| `logo_url` | TEXT | Logo (S3) |
| `commission_rate` | DECIMAL(4,2) | % comisión (default 12%) |
| `bank_account` | VARCHAR | Para retiros |
| `yappy_number` | VARCHAR(15) | Número de Yappy |
| `is_approved` | BOOLEAN | Aprobación por admin |

#### `products`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `seller_id` | UUID FK | Referencia a seller_profiles |
| `category_id` | UUID FK | Referencia a categories |
| `title` | VARCHAR(200) | Título del producto |
| `description` | TEXT | Descripción detallada |
| `brand` | VARCHAR(100) | Marca (opcional) |
| `condition` | ENUM | `new`, `very_good`, `good`, `acceptable` |
| `price` | DECIMAL(10,2) | Precio en USD |
| `status` | ENUM | `active`, `paused`, `sold`, `draft` |
| `views_count` | INTEGER | Contador de visitas |
| `measurements` | JSONB | Medidas exactas de la prenda |
| `created_at` | TIMESTAMP | Auto |

#### `product_variants`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `product_id` | UUID FK | Referencia a products |
| `size` | VARCHAR(20) | Talla (XS, S, M... o número) |
| `color` | VARCHAR(50) | Color |
| `stock` | INTEGER | Unidades disponibles |
| `sku` | VARCHAR(100) | Código de referencia (opcional) |

#### `orders`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `buyer_id` | UUID FK | Referencia a users |
| `seller_id` | UUID FK | Referencia a seller_profiles |
| `status` | ENUM | `pending`, `paid`, `shipped`, `delivered`, `cancelled` |
| `total_amount` | DECIMAL(10,2) | Total a pagar |
| `platform_fee` | DECIMAL(10,2) | Comisión de la plataforma |
| `seller_amount` | DECIMAL(10,2) | Monto neto al vendedor |
| `shipping_address` | JSONB | Dirección de entrega |
| `tracking_number` | VARCHAR | Número de tracking |
| `payment_method` | ENUM | `stripe`, `yappy`, `bank_transfer` |
| `created_at` | TIMESTAMP | Auto |

#### `payments`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `order_id` | UUID FK | Referencia a orders |
| `provider` | ENUM | `stripe`, `yappy` |
| `provider_tx_id` | VARCHAR | ID de transacción del proveedor |
| `status` | ENUM | `pending`, `completed`, `failed`, `refunded` |
| `amount` | DECIMAL(10,2) | Monto procesado |
| `metadata` | JSONB | Datos adicionales del proveedor |

#### `size_guides`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `category_id` | UUID FK | Categoría asociada |
| `chart` | JSONB | Tabla de equivalencias (XS-XXL, US, EU, UK) |
| `calculator_fields` | JSONB | Campos para la calculadora (pecho, cintura, etc.) |

#### `chat_rooms`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `buyer_id` | UUID FK | Comprador |
| `seller_id` | UUID FK | Vendedor |
| `product_id` | UUID FK | Producto en cuestión (opcional) |
| `created_at` | TIMESTAMP | Auto |

#### `chat_messages`
| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | UUID | Clave primaria |
| `room_id` | UUID FK | Referencia a chat_rooms |
| `sender_id` | UUID FK | Remitente |
| `content` | TEXT | Contenido del mensaje |
| `is_read` | BOOLEAN | Estado de lectura |
| `created_at` | TIMESTAMP | Auto |

---

## 13. Criterios de Aceptación del MVP

Todos los siguientes criterios deben cumplirse antes del lanzamiento en producción:

- [ ] Un vendedor puede registrarse, verificar su email, crear su tienda y publicar un producto con fotos en **menos de 10 minutos**
- [ ] Un comprador puede encontrar un producto, consultar la guía de tallas, agregarlo al carrito y completar el pago en **menos de 5 pasos**
- [ ] Un pago con Visa/Mastercard es procesado correctamente por Stripe y el vendedor recibe notificación en tiempo real
- [ ] Un pago con Yappy genera un QR válido y el webhook de confirmación actualiza el estado de la orden correctamente
- [ ] El chat entre comprador y vendedor funciona en tiempo real sin recargar la página
- [ ] La guía de tallas muestra equivalencias correctas para al menos 4 categorías de ropa
- [ ] El panel del administrador puede ver todas las órdenes del día y descargar un reporte en CSV
- [ ] La plataforma carga el catálogo en **menos de 3 segundos** en una conexión de 10 Mbps
- [ ] El pipeline CI/CD ejecuta tests y despliega en staging automáticamente al hacer push a `develop`
- [ ] Los módulos críticos (auth, pagos, órdenes) tienen cobertura de tests **> 80%** con Pytest

---

## 14. Riesgos y Mitigaciones

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|-------------|---------|-----------|
| API de Yappy con documentación limitada o cambios inesperados | Alta | Alto | Contactar directamente a Banco General; construir capa de abstracción de pagos intercambiable |
| Baja adopción de vendedores en el lanzamiento | Media | Alto | Onboarding asistido manual; 0% de comisión los primeros 3 meses como incentivo |
| Fraude en transacciones entre usuarios | Media | Alto | Verificación de identidad del vendedor; retención de fondos 7 días; sistema de reputación con reseñas |
| Problemas de performance con gran volumen de productos | Baja | Medio | Paginación en todos los listados; caching Redis; índices PostgreSQL; CDN para imágenes |
| Cambios en regulaciones de pagos digitales en Panamá | Baja | Medio | Monitorear resoluciones de ASEP; asesoría legal básica antes del lanzamiento |
| Deuda técnica por escalar rápido sin testing adecuado | Media | Medio | Cobertura de tests mínima del 80% en módulos críticos desde el inicio |

---

## 15. Glosario

| Término | Definición |
|---------|-----------|
| **GMV** | Gross Merchandise Value — valor total de mercancía vendida a través de la plataforma |
| **MVP** | Minimum Viable Product — versión mínima funcional del producto para validar el mercado |
| **PLP** | Product Listing Page — página de listado y catálogo de productos |
| **PDP** | Product Detail Page — página de detalle de un producto individual |
| **LCP** | Largest Contentful Paint — métrica de performance web (Google Core Web Vitals) |
| **TTFB** | Time to First Byte — tiempo de respuesta inicial del servidor |
| **SSR** | Server-Side Rendering — renderizado en servidor, clave para SEO |
| **Yappy** | Billetera digital del Banco General de Panamá, ampliamente usada en el mercado local |
| **Comisión** | Porcentaje del precio de venta que retiene la plataforma por facilitar la transacción |
| **CI/CD** | Continuous Integration / Continuous Deployment — pipeline de automatización de código |
| **RTO** | Recovery Time Objective — tiempo máximo aceptable para recuperarse de un fallo |
| **ORM** | Object-Relational Mapper — capa de abstracción entre código Python y la base de datos |
| **PCI-DSS** | Estándar de seguridad para el procesamiento de datos de tarjetas de crédito |
| **Webhook** | Notificación HTTP que un servicio externo (Stripe, Yappy) envía al backend al ocurrir un evento |
| **SKU** | Stock Keeping Unit — código interno único por variante de producto |

---

*Thrift Reborn Marketplace · República de Panamá · 2026*
*Documento confidencial — solo para uso interno del equipo*
