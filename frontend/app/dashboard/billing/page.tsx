import { CreditCard } from "lucide-react";

export default function BillingPage() {
  return (
    <div className="w-full">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-12 flex flex-col items-center justify-center text-center">
        <CreditCard size={48} className="text-thrift-brown/20 mb-4" />
        <p className="text-sm font-medium text-thrift-brown">Sin métodos de pago</p>
        <p className="text-xs text-thrift-brown/50 mt-1">Agrega una tarjeta para comprar fácilmente</p>
        <button className="mt-4 bg-thrift-brown text-thrift-cream px-5 py-2.5 rounded-xl text-sm font-medium hover:bg-thrift-brown-mid transition">
          + Agregar tarjeta
        </button>
      </div>
    </div>
  );
}
