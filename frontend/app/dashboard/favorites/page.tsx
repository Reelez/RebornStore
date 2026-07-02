import { Heart } from "lucide-react";

export default function FavoritesPage() {
  return (
    <div className="w-full">
      <div className="flex gap-6 border-b border-thrift-brown/10 mb-6">
        <button className="text-sm font-medium text-thrift-brown border-b-2 border-thrift-green pb-3">Prendas</button>
        <button className="text-sm text-thrift-brown/50 pb-3">Vendedores</button>
      </div>
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-12 flex flex-col items-center justify-center text-center">
        <Heart size={48} className="text-thrift-brown/20 mb-4" />
        <p className="text-sm font-medium text-thrift-brown">Favoritos</p>
        <p className="text-xs text-thrift-brown/50 mt-1">Las prendas que te gustan en un solo lugar para que puedas verlas cuando quieras</p>
      </div>
    </div>
  );
}
