export default function Footer() {
  return (
    <footer className="bg-thrift-brown text-thrift-cream/60 py-10 px-4">
      <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        <div>
          <p className="text-thrift-cream font-bold text-lg">
            Thrift<span className="text-thrift-green">Reborn</span>
          </p>
          <p className="text-sm mt-1">Marketplace de ropa de segunda mano en Panamá 🇵🇦</p>
        </div>
        <div className="flex gap-6 text-sm">
          <a href="#" className="hover:text-thrift-cream transition-colors">Términos</a>
          <a href="#" className="hover:text-thrift-cream transition-colors">Privacidad</a>
          <a href="#" className="hover:text-thrift-cream transition-colors">Contacto</a>
        </div>
        <p className="text-xs">© 2025 ThriftReborn. Todos los derechos reservados.</p>
      </div>
    </footer>
  );
}
