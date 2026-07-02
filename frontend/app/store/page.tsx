import { Truck, BarChart2, Headphones, Bell, TrendingUp, LayoutDashboard } from "lucide-react";

const benefits = [
  {
    icon: Truck,
    title: "Gestión del Delivery",
    desc: "Nosotros nos encargamos del envío y la logística de tu tienda.",
  },
  {
    icon: BarChart2,
    title: "Ingresos y Resumen",
    desc: "Observa tu rendimiento en tiempo real y gestiona desde la plataforma.",
  },
  {
    icon: Headphones,
    title: "Soporte Continuo",
    desc: "Resuelve todas tus dudas con nuestra plataforma desde la comodidad de casa.",
  },
];

const exclusives = [
  {
    icon: LayoutDashboard,
    title: "Dashboard de Tu Tienda",
    desc: "Administra todos tus productos, inventario y pedidos en un solo lugar, con métricas claras que te ayudan a entender el desempeño de tu tienda.",
  },
  {
    icon: TrendingUp,
    title: "Métricas de Tu Tienda",
    desc: "Accede a datos detallados de visitas, conversión y ventas en tiempo real para tomar mejores decisiones.",
  },
  {
    icon: Bell,
    title: "Integración con WhatsApp",
    desc: "Recibe los pedidos de tus compradores directamente en tu WhatsApp y atiéndelos desde donde estés.",
  },
];

const mobileFeatures = [
  "Órdenes en tiempo real",
  "Notificaciones y seguimiento",
  "Dashboard y métricas",
];

export default function StorePage() {
  return (
    <div className="bg-thrift-cream min-h-screen">

      {/* Hero */}
      <section className="max-w-4xl mx-auto px-6 py-16 flex items-center justify-between gap-8">
        <div className="flex-1">
          <h1 className="text-4xl font-bold text-thrift-brown leading-tight">
            Crea tu propia<br />tienda online
          </h1>
          <p className="mt-4 text-thrift-brown/60 text-sm leading-relaxed">
            Maneja tu negocio, nosotros nos encargamos de la logística.
          </p>
          <div className="flex gap-3 mt-6">
            <button className="bg-thrift-brown text-thrift-cream text-sm px-5 py-2.5 rounded-xl font-medium hover:bg-thrift-brown-mid transition">
              Ver Planes
            </button>
            <button className="border border-thrift-brown/20 text-sm px-5 py-2.5 rounded-xl font-medium text-thrift-brown hover:bg-thrift-cream-dark transition flex items-center gap-2">
              <span>🛡️</span> Quiero garantías
            </button>
          </div>
        </div>
        <div className="hidden md:flex text-8xl select-none">🛍️</div>
      </section>

      {/* Benefits */}
      <section className="max-w-4xl mx-auto px-6 pb-12">
        <div className="bg-thrift-cream border border-thrift-brown/10 rounded-2xl p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
          {benefits.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="flex items-start gap-3">
              <div className="w-9 h-9 rounded-full bg-thrift-green-light flex items-center justify-center shrink-0">
                <Icon size={16} className="text-thrift-green" />
              </div>
              <div>
                <p className="text-sm font-semibold text-thrift-brown">{title}</p>
                <p className="text-xs text-thrift-brown/50 mt-0.5 leading-relaxed">{desc}</p>
              </div>
            </div>
          ))}
        </div>
      </section>


      {/* Virtual Store Banner */}
      <section className="max-w-4xl mx-auto px-6 pb-16">
        <div className="bg-thrift-brown rounded-2xl overflow-hidden flex items-center justify-between p-8 gap-6">
          <div className="flex-1">
            <h2 className="text-2xl font-bold text-thrift-cream leading-tight">
              Tu Nueva<br />Tienda<br />Virtual
            </h2>
            <p className="mt-3 text-thrift-cream/60 text-sm">
              +500 negocios están potenciando sus ventas con sus Tiendas Oficiales en ThriftReborn.
            </p>
            <button className="mt-5 bg-thrift-green text-thrift-cream text-sm px-5 py-2.5 rounded-xl font-medium hover:bg-thrift-green-dark transition">
              Quiero mi tienda oficial
            </button>
          </div>
          <div className="hidden md:block w-48 h-32 bg-thrift-cream/10 rounded-xl flex items-center justify-center text-5xl">
            🏪
          </div>
        </div>
      </section>

      {/* Exclusive Features */}
      <section className="max-w-4xl mx-auto px-6 pb-16">
        <p className="text-xs text-thrift-green font-semibold text-center mb-1">Exclusivo Para Ti</p>
        <h2 className="text-xl font-bold text-thrift-brown text-center mb-2">Administra tu Tienda Oficial</h2>
        <p className="text-xs text-thrift-brown/50 text-center mb-8">con herramientas prácticas e intuitivas</p>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {exclusives.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="bg-thrift-cream border border-thrift-brown/10 rounded-2xl p-5">
              <div className="w-10 h-10 rounded-xl bg-thrift-cream-dark flex items-center justify-center mb-4">
                <Icon size={18} className="text-thrift-brown-mid" />
              </div>
              <p className="text-sm font-semibold text-thrift-brown">{title}</p>
              <p className="text-xs text-thrift-brown/50 mt-1.5 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Mobile */}
      <section className="max-w-4xl mx-auto px-6 pb-20">
        <div className="flex items-center justify-between gap-8">
          <div className="flex-1">
            <span className="text-[10px] bg-thrift-green-light text-thrift-green font-bold px-2 py-0.5 rounded-full">NUEVO</span>
            <h2 className="text-2xl font-bold text-thrift-brown mt-3 leading-tight">
              Tu tienda,<br />siempre contigo
            </h2>
            <p className="text-sm text-thrift-brown/50 mt-3 leading-relaxed">
              Ahora puedes manejar el dashboard de tu tienda desde la app oficial de ThriftReborn, con notificaciones en tiempo real y acceso a tus métricas desde tu celular.
            </p>
            <ul className="mt-5 space-y-3">
              {mobileFeatures.map((f, i) => (
                <li key={f} className="flex items-center gap-3 text-sm text-thrift-brown-mid">
                  <span className="w-6 h-6 rounded-full bg-thrift-cream-dark text-xs flex items-center justify-center font-bold text-thrift-brown/50">
                    {i + 1}
                  </span>
                  {f}
                </li>
              ))}
            </ul>
          </div>
          <div className="hidden md:flex w-48 h-80 bg-thrift-brown rounded-3xl items-center justify-center text-6xl shrink-0">
            📱
          </div>
        </div>
      </section>

    </div>
  );
}
