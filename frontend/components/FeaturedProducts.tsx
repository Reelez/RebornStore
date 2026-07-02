const PRODUCTS = [
  { id: 1, emoji: "👗", name: "Vestido floral talla S", price: 12, condition: "Excelente", seller: "María G.", category: "Vestidos" },
  { id: 2, emoji: "👟", name: "Nike Air Max blancos", price: 35, condition: "Buen estado", seller: "Carlos R.", category: "Zapatos" },
  { id: 3, emoji: "👜", name: "Bolso Coach marrón", price: 20, condition: "Excelente", seller: "Sofía M.", category: "Accesorios" },
  { id: 4, emoji: "🧥", name: "Chaqueta denim vintage", price: 28, condition: "Muy buen estado", seller: "Luis P.", category: "Abrigos" },
  { id: 5, emoji: "👕", name: "Polo Ralph Lauren M", price: 15, condition: "Excelente", seller: "Ana T.", category: "Camisas" },
  { id: 6, emoji: "👖", name: "Jeans Levi's 501 W30", price: 22, condition: "Buen estado", seller: "Pedro A.", category: "Pantalones" },
  { id: 7, emoji: "🧣", name: "Bufanda de lana", price: 8, condition: "Como nuevo", seller: "Valeria C.", category: "Accesorios" },
  { id: 8, emoji: "🩱", name: "Body crop top negro", price: 9, condition: "Excelente", seller: "Daniela F.", category: "Tops" },
];

const CONDITION_COLOR: Record<string, string> = {
  "Como nuevo": "bg-thrift-green-light text-thrift-green",
  "Excelente": "bg-thrift-green-light text-thrift-green-dark",
  "Muy buen estado": "bg-thrift-cream-dark text-thrift-brown-mid",
  "Buen estado": "bg-thrift-cream-dark text-thrift-brown",
};

export default function FeaturedProducts() {
  return (
    <section id="products" className="py-16 px-4 bg-thrift-cream-dark">
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-2xl font-bold text-thrift-brown">Prendas destacadas</h2>
            <p className="text-thrift-brown/60 text-sm mt-1">Publicaciones recientes de vendedores en Panamá</p>
          </div>
          <a href="#" className="text-sm text-thrift-green font-semibold hover:underline">
            Ver todo →
          </a>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {PRODUCTS.map((p) => (
            <div
              key={p.id}
              className="group border border-thrift-brown/15 rounded-2xl overflow-hidden hover:shadow-md transition-shadow cursor-pointer bg-thrift-cream"
            >
              <div className="bg-thrift-cream-dark h-40 flex items-center justify-center text-5xl group-hover:scale-105 transition-transform duration-200">
                {p.emoji}
              </div>
              <div className="p-3">
                <span className="text-xs text-thrift-brown/50">{p.category}</span>
                <p className="text-sm font-semibold text-thrift-brown leading-tight mt-0.5 truncate">{p.name}</p>
                <div className="flex items-center justify-between mt-2">
                  <span className="text-thrift-green font-bold text-sm">${p.price.toFixed(2)}</span>
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${CONDITION_COLOR[p.condition] ?? "bg-thrift-cream-dark text-thrift-brown-mid"}`}>
                    {p.condition}
                  </span>
                </div>
                <p className="text-xs text-thrift-brown/50 mt-1">por {p.seller}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
