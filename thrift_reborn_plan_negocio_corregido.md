# Thrift Reborn — Plan de Negocio (Documentación Corregida)
> Documento de referencia para proyecto semestral. Mapea el contenido real del sistema a la estructura de 11 secciones requerida.
> **Corrección aplicada:** aclaración del modelo de comisión única — el vendedor paga una sola comisión (10% + $0.25); Thrift Reborn cubre internamente el fee de Stripe/Yappy con esa misma comisión. El vendedor nunca ve un cobro adicional por procesamiento de pago.

---

## 1. Sumario Ejecutivo

Thrift Reborn es un marketplace panameño de ropa de segunda mano que conecta vendedores individuales con compradores que buscan moda asequible y sostenible. La plataforma opera bajo un modelo de **comisión única por venta**: el vendedor paga **10% + $0.25 USD** por transacción completada, con un incentivo de lanzamiento de 0% de comisión durante los primeros 3 meses desde la primera venta del vendedor.

**Aclaración sobre el modelo de comisión (importante):** el vendedor solo ve y paga un cargo — el 10% + $0.25. De ese monto, Thrift Reborn cubre internamente el fee que cobran los procesadores de pago (Stripe / Yappy) por procesar la transacción. El vendedor **nunca es cobrado dos veces** ni ve un cargo separado por "procesamiento de pago"; ese costo lo absorbe la plataforma como parte de su operación, no como un cobro adicional visible al usuario.

El negocio resuelve dos problemas reales del mercado panameño:
1. La falta de una plataforma local confiable para compraventa de ropa usada.
2. La necesidad de reducir el desperdicio textil mediante la economía circular.

El modelo de ingresos es simple y escalable: la comisión única cobrada al vendedor (10% + $0.25) es la única fuente de ingreso de la plataforma. De ese ingreso, Thrift Reborn paga el costo del procesamiento de pago (fee de Stripe/Yappy) y los costos de infraestructura, reteniendo la diferencia como margen neto. Los fondos de los vendedores se liberan 7 días después de la confirmación de entrega, con pagos semanales los lunes.

---

## 2. Descripción del Producto

### a) Características principales
- Marketplace web responsive (Next.js 14 + Tailwind CSS).
- Publicación de prendas con fotos, descripción, talla y precio.
- Flujo de compra con pasarela de pago integrada (Stripe y Yappy).
- **Comisión única y transparente:** el vendedor ve un solo cargo (10% + $0.25) sobre el precio de venta; no hay cargos ocultos ni dobles comisiones por procesamiento de pago.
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
                    [Ledger: comisión única del vendedor]
                                      ↓
                (Plataforma paga fee del procesador internamente)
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
| Comisión al vendedor | 10% + $0.25 (única, sin cargos ocultos) | 0% | 0% |

**Ventaja competitiva:** Thrift Reborn es el único marketplace local con pagos procesados, protección al comprador y enfoque exclusivo en ropa de segunda mano en Panamá. Además, su modelo de comisión única (sin cargos duplicados por procesamiento de pago) es más transparente que cobrar comisión de plataforma y fee de procesador por separado, práctica común en otros marketplaces.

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
4. **Comisión única y transparente:** el vendedor paga un solo cargo (10% + $0.25); la plataforma absorbe el fee del procesador de pago sin trasladarlo como cargo adicional.
5. Enfoque exclusivo en moda, con UX diseñada para esa categoría.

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

### b) Análisis de mercado (producto/competencia)

- **Precio:** Comisión única de 10% + $0.25 por venta, cobrada solo al vendedor. El comprador no paga cargos adicionales, y el vendedor no ve un segundo cargo por procesamiento de pago (ese costo lo absorbe la plataforma).
- **Promoción:** Incentivo de 0% comisión los primeros 3 meses para atraer vendedores.
- **Publicidad:** Redes sociales (Instagram, TikTok), influencers de moda sostenible, marketing de contenidos.
- **Plan de ingreso al mercado:** Estrategia de lado de oferta primero — onboarding agresivo de vendedores con el incentivo de comisión cero para construir catálogo antes de activar campañas de comprador. El mensaje de "sin cargos ocultos" es parte clave de la propuesta de valor en la comunicación con vendedores.

### c) Sistema de ventas

- **Clientes potenciales:** Vendedores con inventario de ropa usada en buen estado; compradores con presupuesto ajustado o interés en moda sostenible.
- **Plan de ventas:** Funnel digital: anuncio → landing → registro → primera publicación.
- **Precios y descuentos:** Los vendedores fijan el precio; la plataforma retiene automáticamente la comisión única (10% + $0.25) al completar la venta. No se factura ningún cargo adicional al vendedor.
- **Control de ventas:** Dashboard del vendedor con historial de transacciones, balance disponible y pendiente, y reportes de payout — mostrando siempre un único concepto de "comisión de la plataforma", nunca desglosado en comisión + fee de procesador.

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
| Stripe | Procesamiento de pagos internacional (fee absorbido por la plataforma) |
| Yappy (Banco General) | Pagos locales Panamá (fee absorbido por la plataforma) |
| AWS / Render | Hosting en la nube |
| GitHub | Control de versiones y CI/CD |

### d) Proceso productivo (flujo de una venta)
1. Vendedor publica prenda (foto, descripción, precio).
2. Comprador realiza pago vía Stripe o Yappy.
3. La plataforma cobra al vendedor la comisión única (10% + $0.25) y crea una orden; internamente, la plataforma cubre el fee del procesador de pago con parte de esa comisión.
4. Vendedor despacha la prenda.
5. Comprador confirma recepción.
6. Fondos entran en hold 7 días.
7. Pasado el hold, balance del vendedor cambia a "disponible" (ya neto de la única comisión aplicada).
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
El equipo inicial es crítico para la calidad del producto. Un error en el motor de comisiones o en el ledger de pagos —por ejemplo, cobrar por error una comisión duplicada o no cubrir correctamente el fee del procesador— puede generar pérdidas directas o pérdida de confianza de los vendedores. Por esto, se requiere una cultura de testing riguroso (36 tests automatizados ya implementados en el backend, incluyendo pruebas específicas sobre el cálculo correcto de la comisión única).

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
Permiten monitorear la salud del negocio, la rentabilidad por transacción, y la capacidad de cubrir costos operativos (hosting, fee de procesadores de pago, soporte) sin necesidad de trasladar cargos adicionales al vendedor.

### b) Estado de resultados (proyección mes 6)

| Concepto | Monto estimado | Nota |
|---|---|---|
| Ingresos por comisión única (200 ventas × $12 promedio × 10% + $0.25) | $290 | Único cargo visible para el vendedor |
| Costos de hosting / infraestructura | −$80 | Costo operativo interno |
| Fee de Stripe/Yappy (absorbido por la plataforma) | −$60 | Costo operativo interno; **no se traslada al vendedor** |
| **Utilidad neta estimada** | **$150** | |

**Nota clave:** el fee de Stripe/Yappy (−$60) es un **costo operativo de la plataforma**, no un segundo cargo al vendedor. El vendedor solo paga la comisión del 10% + $0.25 reflejada en la primera línea; ese ingreso ya contempla, implícitamente, el margen necesario para cubrir el fee del procesador y aun así dejar utilidad.

### c) Recursos y uso
- Capital inicial: infraestructura (Docker/cloud), dominio, diseño.
- Ingresos: comisión única retenida automáticamente por el sistema al vendedor; de ese ingreso la plataforma cubre el fee del procesador de pago como costo interno.

### d) Balance general simplificado
- **Activos:** Saldo en cuenta de cobros (Stripe), código fuente (activo intangible).
- **Pasivos:** Saldos pendientes de pago a vendedores (held funds), netos de la comisión única ya aplicada.
- **Patrimonio:** Capital del fundador + utilidades acumuladas.

### e) Flujo de efectivo
- Entrada: comisión única retenida en el momento de la venta (10% + $0.25).
- Salida: fee del procesador de pago (costo interno, no visible al vendedor), payouts semanales a vendedores (lunes), costos de infraestructura mensuales.

### f) Justificación de la necesidad de recursos
La infraestructura cloud y el fee de los procesadores de pago son los principales costos fijos y variables, respectivamente. Al absorber el fee del procesador dentro de la comisión única, la plataforma mantiene una propuesta de valor simple para el vendedor ("un solo cargo, sin sorpresas") mientras preserva margen suficiente para cubrir ambos costos y generar utilidad.

---

## 9. Entidades Crediticias

### a) Dónde Buscar Financiamiento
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
- Términos y Condiciones del marketplace que regulen la relación plataforma-vendedor-comprador, especificando con claridad que la comisión cobrada al vendedor es única e incluye el procesamiento de pago.
- Política de privacidad (datos personales y de pago).
- Contrato implícito de comisión aceptado al momento del registro del vendedor, donde se explicita que no habrá cargos adicionales por procesamiento.

---

## 11. Seguros

### 11.1 Tipos de seguros requeridos
| Tipo | Relevancia para Thrift Reborn |
|---|---|
| Seguro de responsabilidad civil | Cubre reclamaciones por disputas no resueltas entre compradores y vendedores |
| Seguro de errores y omisiones (E&O) | Cubre errores en el procesamiento de pagos o en el cálculo de la comisión única (por ejemplo, un cobro duplicado accidental) |
| Seguro cibernético | Cubre brechas de datos de usuarios y transacciones |

La importancia de estos seguros es crítica dado que la plataforma maneja dinero de terceros (fondos en hold). Un error técnico en el ledger —incluyendo errores en el cálculo o aplicación de la comisión única— o una brecha de seguridad podría generar pérdidas significativas sin cobertura.

---

## Resumen de la corrección aplicada

| Antes (impreciso) | Ahora (corregido) |
|---|---|
| "La plataforma absorbe las comisiones de los procesadores de pago... y retiene un margen neto" (podía sonar a que hay dos comisiones separadas) | El vendedor paga **una sola comisión** (10% + $0.25). Ese ingreso ya cubre internamente el fee de Stripe/Yappy; la plataforma no traslada un segundo cargo al vendedor. |
| Estado de resultados sin aclaración | Se añadió nota explícita: el fee de Stripe/Yappy es costo operativo interno, no un cargo adicional visible al vendedor. |
| Mensaje de marketing genérico | Se incorpora "comisión única y transparente, sin cargos ocultos" como parte de la propuesta de valor y ventaja competitiva. |

---

## Entregables del proyecto

| Entregable | Peso | Estado |
|---|---|---|
| Word (documento plan de negocio) | 30% | Actualizar con esta corrección |
| PowerPoint (presentación 16:9 PPTX + PDF) | 30% | Actualizar con esta corrección |
| Conferencia Individual | 40% | Guía ya preparada; incorporar aclaración al hablar del modelo de comisión |
