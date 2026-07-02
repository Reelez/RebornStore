import { ShoppingBag } from "lucide-react";

export default function PurchasesPage() {
  return (
    <div className="w-full">
      <div className="flex items-center gap-3 mb-4">
        <select className="px-3 py-2 rounded-xl border border-thrift-brown/15 text-sm focus:outline-none bg-thrift-cream text-thrift-brown">
          <option>Todos</option>
          <option>Completados</option>
          <option>En proceso</option>
          <option>Cancelados</option>
        </select>
        <select className="px-3 py-2 rounded-xl border border-thrift-brown/15 text-sm focus:outline-none bg-thrift-cream text-thrift-brown">
          <option>Más reciente primero</option>
          <option>Más antiguo primero</option>
        </select>
        <div className="ml-auto">
          <input placeholder="Filtrar Resultados" className="px-3 py-2 rounded-xl border border-thrift-brown/15 text-sm focus:outline-none focus:ring-2 focus:ring-thrift-green bg-thrift-cream text-thrift-brown" />
        </div>
      </div>
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-12 flex flex-col items-center justify-center text-center">
        <ShoppingBag size={48} className="text-thrift-brown/20 mb-4" />
        <p className="text-sm font-medium text-thrift-brown">Aún no tienes compras</p>
        <p className="text-xs text-thrift-brown/50 mt-1">Explora las prendas disponibles y encuentra algo que te guste</p>
        <button className="mt-4 bg-thrift-brown text-thrift-cream px-5 py-2.5 rounded-xl text-sm font-medium hover:bg-thrift-brown-mid transition">
          Explorar prendas
        </button>
      </div>
    </div>
  );
}
