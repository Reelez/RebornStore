import { Ticket } from "lucide-react";

export default function CouponsPage() {
  return (
    <div className="w-full">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-12 flex flex-col items-center justify-center text-center">
        <Ticket size={48} className="text-thrift-brown/20 mb-4" />
        <p className="text-sm font-medium text-thrift-brown">No tienes cupones disponibles</p>
        <p className="text-xs text-thrift-brown/50 mt-1">Tus cupones de descuento aparecerán aquí</p>
      </div>
    </div>
  );
}
