export default function Hero() {
  return (
    <section className="bg-thrift-cream py-20 px-4">
      <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center gap-12">
        <div className="flex-1 text-center md:text-left">
          <span className="inline-block bg-thrift-green-light text-thrift-green text-xs font-semibold px-3 py-1 rounded-full mb-4 uppercase tracking-wide">
            🌿 Moda sostenible en Panamá
          </span>
          <h1 className="text-4xl md:text-5xl font-extrabold text-thrift-brown leading-tight mb-4">
            Dale una segunda vida<br />
            <span className="text-thrift-green">a tu ropa</span>
          </h1>
          <p className="text-thrift-brown/60 text-lg mb-8 max-w-md">
            Compra y vende ropa de segunda mano de forma segura. Moda accesible, bolsillo feliz, planeta contento.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center md:justify-start">
            <a
              href="#products"
              className="bg-thrift-green text-thrift-cream px-6 py-3 rounded-full font-semibold hover:bg-thrift-green-dark transition-colors text-center"
            >
              Explorar prendas
            </a>
            <a
              href="/register"
              className="border border-thrift-green text-thrift-green px-6 py-3 rounded-full font-semibold hover:bg-thrift-green-light transition-colors text-center"
            >
              Empieza a vender
            </a>
          </div>
        </div>

        <div className="flex-1 grid grid-cols-2 gap-3 max-w-sm">
          {HERO_IMAGES.map((item) => (
            <div
              key={item.id}
              className="relative rounded-2xl overflow-hidden aspect-square flex items-end"
              style={{ background: item.bg }}
            >
              <div className="absolute inset-0 flex items-center justify-center text-5xl">
                {item.emoji}
              </div>
              <div className="relative z-10 w-full bg-thrift-cream/85 backdrop-blur-sm px-3 py-2">
                <p className="text-xs font-semibold text-thrift-brown">{item.name}</p>
                <p className="text-xs text-thrift-green font-bold">{item.price}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

const HERO_IMAGES = [
  { id: 1, emoji: "👗", name: "Vestido floral", price: "$12.00", bg: "linear-gradient(135deg,#f0e6d3,#e8d5b7)" },
  { id: 2, emoji: "👟", name: "Sneakers Nike", price: "$35.00", bg: "linear-gradient(135deg,#d4e8d8,#b8ddc0)" },
  { id: 3, emoji: "👜", name: "Bolso de cuero", price: "$20.00", bg: "linear-gradient(135deg,#f5e8d0,#edd8b0)" },
  { id: 4, emoji: "🧥", name: "Chaqueta vintage", price: "$28.00", bg: "linear-gradient(135deg,#c8e6d4,#a8d4bc)" },
];
