import { Percent, Phone, Handshake, CalendarClock, XCircle } from "lucide-react";

const rules = [
  { icon: Percent, text: "Thrift Reborn retiene 10% + $0.25 del valor de venta. Si no vendes, no pagas." },
  { icon: Phone, text: "Te daremos el contacto del comprador para que coordines la entrega." },
  { icon: Handshake, text: "En la entrega debes pedirle el código de entrega al comprador. Ingresa este código en tu orden para que se acrediten los fondos." },
  { icon: CalendarClock, text: "Te transferimos tu dinero 7 días después de la entrega del producto." },
  { icon: XCircle, text: "Cancelar una compra incurrirá en una penalización del 10% del valor del producto." },
];

export default function SellPage() {
  return (
    <div className="w-full max-w-2xl mx-auto">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-8">
        <h2 className="text-xl font-semibold text-thrift-brown text-center mb-8">Las Reglas del Juego</h2>

        <div className="space-y-0">
          {rules.map(({ icon: Icon, text }, i) => (
            <div key={i} className={`flex items-start gap-4 py-5 ${i < rules.length - 1 ? "border-b border-thrift-brown/10" : ""}`}>
              <div className="w-9 h-9 rounded-full bg-thrift-cream-dark flex items-center justify-center flex-shrink-0">
                <Icon size={16} className="text-thrift-brown-mid" />
              </div>
              <p className="text-sm text-thrift-brown-mid leading-relaxed">{text}</p>
            </div>
          ))}
        </div>

        <div className="flex gap-3 mt-8">
          <button className="flex-1 bg-thrift-brown text-thrift-cream py-3 rounded-xl text-sm font-medium hover:bg-thrift-brown-mid transition">
            Agregar Tarjeta de Crédito
          </button>
          <button className="flex-1 bg-thrift-brown text-thrift-cream py-3 rounded-xl text-sm font-medium hover:bg-thrift-brown-mid transition">
            Agregar Información Bancaria
          </button>
        </div>
      </div>
    </div>
  );
}
