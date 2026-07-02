"use client";

import { useClerk, useUser } from "@clerk/nextjs";
import { useRouter, usePathname } from "next/navigation";
import {
  User, Tag, ShieldCheck, Ticket, MapPin,
  Heart, CreditCard, ShoppingBag, Receipt,
  Wallet, HelpCircle, LogOut
} from "lucide-react";

const links = [
  { label: "Mi Perfil", href: "/dashboard", icon: User },
  { label: "Empezar a Vender", href: "/dashboard/sell", icon: ShieldCheck },
  { label: "Mis Cupones", href: "/dashboard/coupons", icon: Ticket },
  { label: "Mis Direcciones", href: "/dashboard/addresses", icon: MapPin },
  { label: "Favoritos", href: "/dashboard/favorites", icon: Heart },
  { label: "Facturación", href: "/dashboard/billing", icon: CreditCard },
  { label: "Historial de Compras", href: "/dashboard/purchases", icon: ShoppingBag },
  { label: "Historial de Pagos", href: "/dashboard/payments", icon: Receipt },
  { label: "Wallet", href: "/dashboard/wallet", icon: Wallet },
  { label: "Ayuda", href: "/dashboard/help", icon: HelpCircle },
];

export default function Sidebar() {
  const { signOut } = useClerk();
  const { user } = useUser();
  const router = useRouter();
  const pathname = usePathname();

  return (
    <aside className="w-64 shrink-0 min-h-screen bg-thrift-cream border-r border-thrift-brown/10 flex flex-col py-4">
      <nav className="flex-1 px-3 space-y-0.5">
        {links.map(({ label, href, icon: Icon }) => {
          const active = pathname === href;
          return (
            <button
              key={href}
              onClick={() => router.push(href)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm transition-colors text-left ${
                active
                  ? "bg-thrift-green-light text-thrift-green font-medium"
                  : "text-thrift-brown-mid hover:bg-thrift-cream-dark"
              }`}
            >
              <Icon size={16} className={active ? "text-thrift-green" : "text-thrift-brown/40"} />
              {label}
            </button>
          );
        })}
      </nav>

      <div className="px-3 mt-4 border-t border-thrift-brown/10 pt-4">
        <button
          onClick={() => signOut(() => router.push("/"))}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm text-thrift-brown/60 hover:bg-thrift-cream-dark transition-colors"
        >
          <LogOut size={16} className="text-thrift-brown/40" />
          Cerrar Sesión
        </button>
      </div>
    </aside>
  );
}
