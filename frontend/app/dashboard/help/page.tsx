import { HelpCircle, MessageCircle, Mail } from "lucide-react";

export default function HelpPage() {
  return (
    <div className="max-w-2xl">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-8">
        <h2 className="text-lg font-semibold text-thrift-brown mb-6">¿Cómo podemos ayudarte?</h2>
        <div className="space-y-3">
          <a href="mailto:soporte@thriftreborn.com" className="flex items-center gap-4 p-4 rounded-xl border border-thrift-brown/10 hover:bg-thrift-cream-dark transition">
            <Mail size={20} className="text-thrift-green" />
            <div>
              <p className="text-sm font-medium text-thrift-brown">Envíanos un correo</p>
              <p className="text-xs text-thrift-brown/50">soporte@thriftreborn.com</p>
            </div>
          </a>
          <div className="flex items-center gap-4 p-4 rounded-xl border border-thrift-brown/10">
            <MessageCircle size={20} className="text-thrift-green" />
            <div>
              <p className="text-sm font-medium text-thrift-brown">Chat en vivo</p>
              <p className="text-xs text-thrift-brown/50">Disponible de lunes a viernes, 9am – 6pm</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
