# Thrift Reborn — Plan de Negocio
> Documento de referencia para proyecto semestral. Mapea el contenido real del sistema a la estructura de 11 secciones requerida.

---

## 1. Sumario Ejecutivo

Thrift Reborn es un marketplace panameño de ropa de segunda mano que conecta vendedores individuales con compradores que buscan moda asequible y sostenible. La plataforma opera bajo un modelo de comisión por venta: 10% + $0.25 USD fijo por transacción, con un incentivo de lanzamiento de 0% de comisión durante los primeros 3 meses desde la primera venta del vendedor.

El negocio resuelve dos problemas reales del mercado panameño:
1. La falta de una plataforma local confiable para compraventa de ropa usada.
2. La necesidad de reducir el desperdicio textil mediante la economía circular.

El modelo de ingresos es simple y escalable: la plataforma absorbe las comisiones de los procesadores de pago (Stripe / Yappy) y retiene un margen neto sobre cada venta completada. Los fondos de los vendedores se liberan 7 días después de la confirmación de entrega, con pagos semanales los lunes.

---

## 2. Descripción del Producto

### a) Características principales
- Marketplace web responsive (Next.js 14 + Tailwind CSS).
- Publicación de prendas con fotos, descripción, talla y precio.
- Flujo de compra con pasarela de pago integrada (Stripe y Yappy).
- Panel del vendedor: inventario, balance, historial de ventas y solicitudes de retiro.
- Sistema de retención de fondos (hold de 7 días post-entrega) para protección del comprador.
- Gestión de disputas y reembolsos en 3 ventanas: antes de entrega, durante hold, y después de liberación.

### b) Información Técnica
| Capa | Tecnología |
|---|---|
| Frontend | Next.js 14, Tailwind CSS |
| Backend | FastAPI (Python), SQLAlchemy, Alembic |
| Base de datos | PostgreSQL |
| Caché / locks | Redis |
| Pagos | Stripe, Yappy (Banco General) |
| Infraestructura | Docker Compose, Nginx |
| CI/CD | GitHub Actions |

### c) Diagrama del sistema de servicio
```
Comprador → [Frontend Next.js] → [API FastAPI]
                                      ↓
                              [PostgreSQL + Redis]
                                      ↓
                         [Stripe / Yappy Gateway]
                                      ↓
                              [Ledger de ventas]
                                      ↓
                         [Pago semanal al vendedor]
```

### d) Comparación con la competencia
| Característica | Thrift Reborn | Facebook Marketplace | OLX Panamá |
|---|---|---|---|
| Enfocado en ropa | ✅ Sí | ❌ No (general) | ❌ No (general) |
| Pagos integrados | ✅ Stripe + Yappy | ❌ No | ❌ No |
| Protección comprador | ✅ Hold 7 días | ❌ No | ❌ No |
| Local (Panamá) | ✅ Sí | Parcial | Parcial |
| Comisión | 10% + $0.25 | 0% | 0% |

**Ventaja competitiva:** Thrift Reborn es el único marketplace local con pagos procesados, protección al comprador y enfoque exclusivo en ropa de segunda mano en Panamá.

### e) Planes futuros
- Chat entre comprador y vendedor.
- Guía de tallas integrada.
- Panel de administración con métricas.
- Sistema de reseñas y reputación.
- App móvil (React Native).

---

## 3. Definición de la Empresa

### a) Clase de Negocio
Marketplace digital B2C/C2C de comercio electrónico en el sector de moda sostenible y economía circular.

### b) Objetivos
- **Corto plazo (0–6 meses):** Lanzar el MVP, incorporar los primeros 50 vendedores activos, procesar las primeras 200 transacciones.
- **Mediano plazo (6–18 meses):** Escalar a 500 vendedores, lanzar app móvil, integrar reseñas y sistema de disputas avanzado.
- **Largo plazo (18–36 meses):** Expandir a otros países de Centroamérica, diversificar a otras categorías de segunda mano (electrónica, libros).

### c) Misión
Democratizar el acceso a moda asequible en Panamá, conectando personas que quieren dar nueva vida a su ropa con compradores que valoran el consumo responsable.

### d) Principales Ventajas Competitivas
1. Única plataforma local con pagos integrados (Stripe + Yappy).
2. Protección al comprador con hold de fondos de 7 días.
3. Incentivo de 0% comisión para nuevos vendedores (primeros 3 meses).
4. Enfoque exclusivo en moda, con UX diseñada para esa categoría.

---

## 4. La Mercadotecnia

### a) Análisis de mercado

**Clientes Potenciales:**
- Vendedores: personas de 18–40 años que quieren monetizar ropa que ya no usan.
- Compradores: personas de 16–35 años que buscan ropa de calidad a menor precio.

**Alcance del mercado:**
- Fase 1: Ciudad de Panamá y área metropolitana.
- Fase 2: Todo el territorio nacional.

**Productos sustitutos:**
- Facebook Marketplace (sin protección de pago).
- OLX Panamá (sin protección de pago, no especializado).
- Tiendas de ropa usada físicas.

### b) Análisis producto/competencia

- **Precio:** Comisión 10% + $0.25 por venta (la plataforma no cobra al comprador).
- **Promoción:** Incentivo de 0% comisión los primeros 3 meses para atraer vendedores.
- **Publicidad:** Redes sociales (Instagram, TikTok), influencers de moda sostenible, marketing de contenidos.
- **Plan de ingreso al mercado:** Estrategia de lado de oferta primero — onboarding agresivo de vendedores con el incentivo de comisión cero para construir catálogo antes de activar campañas de comprador.

### c) Sistema de ventas

- **Clientes potenciales:** Vendedores con inventario de ropa usada en buen estado; compradores con presupuesto ajustado o interés en moda sostenible.
- **Plan de ventas:** Funnel digital: anuncio → landing → registro → primera publicación.
- **Precios y descuentos:** Los vendedores fijan el precio; la plataforma retiene la comisión automáticamente al completar la venta.
- **Control de ventas:** Dashboard del vendedor con historial de transacciones, balance disponible y pendiente, y reportes de payout.

---

## 5. Aspectos Técnicos

### a) Localización
Empresa digital, operación remota. Servidores en la nube (AWS / Railway / Render). Domicilio legal en Panamá.

### b) Distribución de infraestructura
- **Desarrollo:** Docker Compose local (PostgreSQL + Redis + FastAPI + Next.js + Nginx).
- **Producción:** Contenedores orquestados con Nginx como reverse proxy.
- **CI/CD:** GitHub Actions para build, tests y deploy automático.

### c) Materias primas y proveedores
| Proveedor | Servicio |
|---|---|
| Stripe | Procesamiento de pagos internacional |
| Yappy (Banco General) | Pagos locales Panamá |
| AWS / Render | Hosting en la nube |
| GitHub | Control de versiones y CI/CD |

### d) Proceso productivo (flujo de una venta)
1. Vendedor publica prenda (foto, descripción, precio).
2. Comprador realiza pago vía Stripe o Yappy.
3. Plataforma retiene la comisión y crea una orden.
4. Vendedor despacha la prenda.
5. Comprador confirma recepción.
6. Fondos entran en hold 7 días.
7. Pasado el hold, balance del vendedor cambia a "disponible".
8. Lunes: payout batch procesa los saldos disponibles.

### e) Control de inventarios
- Cada publicación tiene estado: `active`, `sold`, `paused`, `deleted`.
- El vendedor gestiona su inventario desde su dashboard.
- Al confirmarse la venta, el artículo pasa automáticamente a `sold`.

---

## 6. La Administración y el Personal

### a) Funciones del Administrador
- **Planeación:** Roadmap de producto por fases (MVP → chat → app móvil).
- **Organización:** Equipo técnico (dev fullstack, diseñador UX) + equipo de soporte.
- **Dotación de personal:** Fase inicial con equipo fundador reducido; escalamiento según tracción.
- **Dirección:** Metodología ágil con sprints quincenales.
- **Control:** Métricas clave: GMV (volumen bruto), take rate, vendedores activos, disputas abiertas.

### b) Importancia de la administración de personal
El equipo inicial es crítico para la calidad del producto. Un error en el motor de comisiones o en el ledger de pagos puede generar pérdidas directas o pérdida de confianza de los vendedores. Por esto, se requiere una cultura de testing riguroso (36 tests automatizados ya implementados en el backend).

---

## 7. Costos de Inicio y Financiamiento

### a) Préstamos Bancarios
No aplica en fase inicial. Evaluable en ronda de expansión si se requiere capital para marketing masivo.

### b) Programas de Financiamiento del Gobierno
Explorar programas del MICI (Ministerio de Comercio e Industrias) para startups tecnológicas panameñas.

### c) Fondos Personales
Fase MVP financiada con fondos propios del equipo fundador (bootstrapping).

### d) Otros
- Aceleradoras regionales de startups (Latam).
- Inversión ángel en etapa seed una vez demostrada tracción inicial.

---

## 8. Plan Financiero

### a) Importancia de los estados financieros
Permiten monitorear la salud del negocio, la rentabilidad por transacción, y la capacidad de cubrir costos operativos (hosting, procesadores de pago, soporte).

### b) Estado de resultados (proyección mes 6)
| Concepto | Monto estimado |
|---|---|
| Ingresos por comisiones (200 ventas × $12 promedio × 10% + $0.25) | $290 |
| Costos de hosting / infraestructura | −$80 |
| Comisiones Stripe/Yappy (absorbidas) | −$60 |
| **Utilidad neta estimada** | **$150** |

### c) Recursos y uso
- Capital inicial: infraestructura (Docker/cloud), dominio, diseño.
- Ingresos: comisiones retenidas automáticamente por el sistema.

### d) Balance general simplificado
- **Activos:** Saldo en cuenta de cobros (Stripe), código fuente (activo intangible).
- **Pasivos:** Saldos pendientes de pago a vendedores (held funds).
- **Patrimonio:** Capital del fundador + utilidades acumuladas.

### e) Flujo de efectivo
- Entrada: comisiones retenidas en el momento de la venta.
- Salida: payouts semanales a vendedores (lunes), costos de infraestructura mensuales.

### f) Justificación de recursos
La infraestructura cloud es el principal costo fijo. La automatización del payout semanal y el ledger de pagos elimina costos de operación manual.

---

## 9. Entidades Crediticias

### a) Dónde buscar financiamiento
- **Banco General (Panamá):** Líneas de crédito para emprendedores + integración Yappy ya establecida.
- **Banistmo:** Programa de apoyo a startups.
- **MICI:** Fondos no reembolsables para innovación tecnológica.
- **Aceleradoras:** 500 Startups Latam, Parallel18 (Puerto Rico, accesible a panameños).

---

## 10. La Sección Legal

### 10.1 Propietario Único
Opción de inicio para fase MVP: registro como persona natural con actividad comercial en Panamá.

### 10.2 Sociedades
Para escalamiento: Sociedad Anónima (S.A.) o Sociedad de Responsabilidad Limitada (S.R.L.) en Panamá.

### 10.3 Negocios Conjuntos
No aplica en fase inicial.

### 10.4 Otros
- Términos y Condiciones del marketplace que regulen la relación plataforma-vendedor-comprador.
- Política de privacidad (datos personales y de pago).
- Contrato implícito de comisión aceptado al momento del registro del vendedor.

---

## 11. Seguros

### 11.1 Tipos de seguros requeridos
| Tipo | Relevancia para Thrift Reborn |
|---|---|
| Seguro de responsabilidad civil | Cubre reclamaciones por disputas no resueltas entre compradores y vendedores |
| Seguro de errores y omisiones (E&O) | Cubre errores en el procesamiento de pagos o en el cálculo de comisiones |
| Seguro cibernético | Cubre brechas de datos de usuarios y transacciones |

La importancia de estos seguros es crítica dado que la plataforma maneja dinero de terceros (fondos en hold). Un error técnico en el ledger o una brecha de seguridad podría generar pérdidas significativas sin cobertura.

---

## Entregables del proyecto

| Entregable | Peso | Estado |
|---|---|---|
| Word (documento plan de negocio) | 30% | Por completar con este contenido |
| PowerPoint (presentación 16:9 PPTX + PDF) | 30% | Por completar |
| Conferencia Individual | 40% | Por preparar |




# cosas por agregar
* jugeutes 
* zapatos
* cuna de bebe
* 
