const STEPS = [
  {
    icon: "📸",
    title: "Fotografía tu prenda",
    desc: "Toma fotos con tu celular y sube tu publicación en menos de 2 minutos.",
  },
  {
    icon: "💰",
    title: "Pon tu precio",
    desc: "Tú decides cuánto cobrar. Nosotros solo tomamos una pequeña comisión cuando vendas.",
  },
  {
    icon: "🤝",
    title: "Vende y cobra",
    desc: "El comprador paga de forma segura. Recibes tu dinero al confirmar la entrega.",
  },
];

export default function HowItWorks() {
  return (
    <section className="py-16 px-4 bg-thrift-cream">
      <div className="max-w-6xl mx-auto text-center">
        <h2 className="text-2xl font-bold text-thrift-brown mb-2">¿Cómo funciona?</h2>
        <p className="text-thrift-brown/60 mb-12">Vender es fácil, rápido y sin complicaciones.</p>

        <div className="grid md:grid-cols-3 gap-8">
          {STEPS.map((step, i) => (
            <div key={i} className="bg-thrift-cream-dark border border-thrift-brown/10 rounded-2xl p-8 shadow-sm">
              <div className="text-5xl mb-4">{step.icon}</div>
              <h3 className="font-bold text-thrift-brown mb-2">{step.title}</h3>
              <p className="text-thrift-brown/60 text-sm leading-relaxed">{step.desc}</p>
            </div>
          ))}
        </div>

        <div className="mt-10">
          <a
            href="/register"
            className="inline-block bg-thrift-green text-thrift-cream px-8 py-3 rounded-full font-semibold hover:bg-thrift-green-dark transition-colors"
          >
            Crear mi cuenta gratis
          </a>
        </div>
      </div>
    </section>
  );
}
