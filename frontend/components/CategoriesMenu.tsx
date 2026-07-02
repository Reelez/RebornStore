"use client";

import { useState, useEffect } from "react";
import { X, ChevronDown, ChevronUp, Crown, TrendingUp, Tag, Store, Percent } from "lucide-react";

const trends = [
  { label: "Nueva Mercancía", icon: TrendingUp, href: "/nueva-mercancia" },
  { label: "Marca Oficial", icon: Tag, href: "/marca-oficial" },
  { label: "Tienda Oficial", icon: Store, href: "/tienda-oficial" },
  { label: "Descuentos", icon: Percent, href: "/descuentos" },
];

const categories = [
  {
    label: "Ropa de Mujer",
    emoji: "👗",
    subcategories: ["Suéter", "Camisa", "Pantalón", "Shorts", "Abrigos", "Vestidos", "Faldas"],
  },
  {
    label: "Ropa de Hombre",
    emoji: "👔",
    subcategories: ["Suéter", "Camisa", "Pantalón", "Shorts", "Abrigos"],
  },
  {
    label: "Ropa para Bebés",
    emoji: "🍼",
    subcategories: ["Bodys", "Pijamas", "Conjuntos", "Zapatos", "Gorros"],
  },
  {
    label: "Ropa para Niños",
    emoji: "🧒",
    subcategories: ["Suéter", "Camisa", "Pantalón", "Shorts", "Abrigos"],
  },
  {
    label: "Accesorios",
    emoji: "👜",
    subcategories: ["Relojes", "Carteras", "Lentes", "Gorras"],
  },
  {
    label: "Perfumes",
    emoji: "🌸",
    subcategories: ["Para ella", "Para él", "Unisex"],
  },
];

export default function CategoriesMenu() {
  const [open, setOpen] = useState(false);
  const [expanded, setExpanded] = useState<number | null>(null);

  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
    return () => { document.body.style.overflow = ""; };
  }, [open]);

  return (
    <>
      <button
        onClick={() => setOpen(true)}
        className="flex items-center gap-1.5 text-sm font-medium text-thrift-brown hover:text-thrift-green transition px-3 py-2 rounded-xl hover:bg-thrift-cream-dark shrink-0"
      >
        <span className="text-base">☰</span>
        <span className="hidden sm:inline">Categorías</span>
      </button>

      {/* Overlay */}
      {open && (
        <div
          className="fixed inset-0 bg-black/40 z-40 backdrop-blur-sm"
          onClick={() => setOpen(false)}
        />
      )}

      {/* Sidebar */}
      <div
        className={`fixed top-0 left-0 h-full w-72 bg-thrift-cream z-50 shadow-2xl flex flex-col transition-transform duration-300 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-thrift-brown/10">
          <span className="font-bold text-thrift-brown text-base">Explorar</span>
          <button
            onClick={() => setOpen(false)}
            className="w-8 h-8 rounded-full hover:bg-thrift-cream-dark flex items-center justify-center transition"
          >
            <X size={16} className="text-thrift-brown/50" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto">
          {/* Tendencias */}
          <div className="px-5 pt-5 pb-3">
            <p className="text-[11px] font-bold text-thrift-brown/40 uppercase tracking-widest mb-3">
              Tendencias
            </p>
            <div className="space-y-0.5">
              {trends.map(({ label, icon: Icon }) => (
                <button
                  key={label}
                  onClick={() => setOpen(false)}
                  className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm text-thrift-brown hover:bg-thrift-green-light hover:text-thrift-green transition text-left"
                >
                  <Icon size={15} className="text-thrift-green shrink-0" />
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div className="mx-5 border-t border-thrift-brown/10 my-2" />

          {/* VIP */}
          <div className="px-5 pb-3">
            <button
              onClick={() => setOpen(false)}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl bg-gradient-to-r from-yellow-400 to-yellow-500 text-thrift-brown text-sm font-bold hover:from-yellow-300 transition"
            >
              <Crown size={15} />
              VIP — Ropa Nueva
            </button>
          </div>

          <div className="mx-5 border-t border-thrift-brown/10 my-2" />

          {/* Subastas */}
          <div className="px-5 pb-3">
            <button
              onClick={() => setOpen(false)}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl bg-gradient-to-r from-thrift-green to-thrift-green-dark text-thrift-cream text-sm font-bold hover:from-thrift-green-dark transition"
            >
              <span>🔨</span>
              Subastas
            </button>
          </div>

          <div className="mx-5 border-t border-thrift-brown/10 my-2" />

          {/* Categories */}
          <div className="px-5 pt-2 pb-6">
            <p className="text-[11px] font-bold text-thrift-brown/40 uppercase tracking-widest mb-3">
              Categorías
            </p>
            <div className="space-y-0.5">
              {categories.map((cat, i) => (
                <div key={cat.label}>
                  <button
                    onClick={() => setExpanded(expanded === i ? null : i)}
                    className="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-sm text-thrift-brown hover:bg-thrift-cream-dark transition"
                  >
                    <span className="flex items-center gap-2.5">
                      <span>{cat.emoji}</span>
                      {cat.label}
                    </span>
                    {expanded === i
                      ? <ChevronUp size={14} className="text-thrift-brown/40" />
                      : <ChevronDown size={14} className="text-thrift-brown/40" />
                    }
                  </button>

                  {expanded === i && (
                    <div className="ml-8 mt-1 mb-1 space-y-0.5">
                      {cat.subcategories.map((sub) => (
                        <button
                          key={sub}
                          onClick={() => setOpen(false)}
                          className="w-full text-left text-sm text-thrift-brown/60 hover:text-thrift-green py-1.5 px-3 rounded-lg hover:bg-thrift-green-light transition"
                        >
                          {sub}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
