import { Wallet } from "lucide-react";

export default function WalletPage() {
  return (
    <div className="w-full">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-10 text-center mb-4">
        <p className="text-xs text-thrift-brown/50 uppercase tracking-widest mb-1">Saldo Disponible</p>
        <p className="text-4xl font-bold text-thrift-brown mt-1">$0.00</p>
        <button className="mt-4 bg-thrift-brown text-thrift-cream px-6 py-2.5 rounded-xl text-sm font-medium hover:bg-thrift-brown-mid transition">
          Retirar Saldo
        </button>
      </div>

      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-6">
        <h3 className="text-sm font-semibold text-thrift-brown mb-6">Movimientos</h3>
        <div className="flex flex-col items-center justify-center py-12 text-center">
          <Wallet size={48} className="text-thrift-brown/20 mb-4" />
          <p className="text-sm font-medium text-thrift-brown">Wallet vacía</p>
          <p className="text-xs text-thrift-brown/50 mt-1">Maneja tus reembolsos, retira tu saldo o compra de forma sencilla</p>
        </div>
      </div>
    </div>
  );
}
