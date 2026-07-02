import { Receipt } from "lucide-react";

export default function PaymentsPage() {
  return (
    <div className="w-full">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-12 flex flex-col items-center justify-center text-center">
        <Receipt size={48} className="text-thrift-brown/20 mb-4" />
        <p className="text-sm font-medium text-thrift-brown">Aún no tienes pagos</p>
        <p className="text-xs text-thrift-brown/50 mt-1">Tu historial de pagos aparecerá aquí</p>
      </div>
    </div>
  );
}
