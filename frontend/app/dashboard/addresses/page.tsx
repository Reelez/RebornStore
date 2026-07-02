import { MapPin } from "lucide-react";

export default function AddressesPage() {
  return (
    <div className="w-full">
      <button className="mb-4 bg-thrift-brown text-thrift-cream px-4 py-2.5 rounded-xl text-sm font-medium hover:bg-thrift-brown-mid transition">
        + Agregar Dirección
      </button>
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-12 flex flex-col items-center justify-center text-center">
        <MapPin size={48} className="text-thrift-brown/20 mb-4" />
        <p className="text-sm font-medium text-thrift-brown">No tienes direcciones creadas</p>
      </div>
    </div>
  );
}
