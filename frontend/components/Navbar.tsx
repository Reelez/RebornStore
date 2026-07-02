"use client";

import { SignInButton, SignUpButton, SignedIn, SignedOut } from "@clerk/nextjs";
import { ShoppingCart, Store, MapPin, Search, Heart, Bell } from "lucide-react";
import UserMenu from "./UserMenu";
import CategoriesMenu from "./CategoriesMenu";
import Link from "next/link";

export default function Navbar() {
  return (
    <nav className="sticky top-0 z-50 bg-thrift-cream border-b border-thrift-brown/15 shadow-sm">
      <div className="max-w-screen-2xl mx-auto px-6 py-3 flex items-center gap-4">

        {/* Logo */}
        <a href="/" className="text-xl font-bold text-thrift-green tracking-tight shrink-0">
          Thrift<span className="text-thrift-brown">Reborn</span>
        </a>

        {/* Categories */}
        <CategoriesMenu />

        {/* Search */}
        <div className="flex-1 max-w-2xl">
          <div className="relative">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-thrift-brown/40" />
            <input
              type="text"
              placeholder="Busca prendas, marcas y más"
              className="w-full pl-9 pr-4 py-2.5 rounded-xl border border-thrift-brown/20 text-sm focus:outline-none focus:ring-2 focus:ring-thrift-green focus:border-transparent bg-thrift-cream-dark text-thrift-brown placeholder:text-thrift-brown/40"
            />
          </div>
        </div>

        {/* Right actions */}
        <div className="flex items-center gap-1 ml-auto shrink-0">

          {/* Enviar a */}
          <button className="hidden lg:flex items-center gap-1.5 px-3 py-2 rounded-xl hover:bg-thrift-cream-dark transition text-left">
            <MapPin size={15} className="text-thrift-green shrink-0" />
            <div className="leading-tight">
              <p className="text-[10px] text-thrift-brown/50">Enviar a</p>
              <p className="text-xs font-semibold text-thrift-brown">Ciudad de Panamá</p>
            </div>
          </button>

          {/* Tienda */}
          <Link
            href="/store"
            className="flex flex-col items-center justify-center px-3 py-2 rounded-xl hover:bg-thrift-cream-dark transition gap-0.5"
            title="Mi Tienda"
          >
            <Store size={20} className="text-thrift-brown-mid" />
            <span className="text-[10px] text-thrift-brown/50 hidden lg:block">Tienda</span>
          </Link>

          {/* Favoritos */}
          <SignedIn>
            <Link
              href="/dashboard/favorites"
              className="flex flex-col items-center justify-center px-3 py-2 rounded-xl hover:bg-thrift-cream-dark transition gap-0.5"
              title="Favoritos"
            >
              <Heart size={20} className="text-thrift-brown-mid" />
              <span className="text-[10px] text-thrift-brown/50 hidden lg:block">Favoritos</span>
            </Link>
          </SignedIn>

          {/* Notificaciones */}
          <SignedIn>
            <button className="flex flex-col items-center justify-center px-3 py-2 rounded-xl hover:bg-thrift-cream-dark transition gap-0.5 relative">
              <Bell size={20} className="text-thrift-brown-mid" />
              <span className="text-[10px] text-thrift-brown/50 hidden lg:block">Alertas</span>
            </button>
          </SignedIn>

          {/* Carrito */}
          <Link
            href="/cart"
            className="flex flex-col items-center justify-center px-3 py-2 rounded-xl hover:bg-thrift-cream-dark transition gap-0.5 relative"
            title="Carrito"
          >
            <div className="relative">
              <ShoppingCart size={20} className="text-thrift-brown-mid" />
              <span className="absolute -top-1.5 -right-1.5 w-4 h-4 bg-thrift-green text-thrift-cream text-[10px] font-bold rounded-full flex items-center justify-center">
                0
              </span>
            </div>
            <span className="text-[10px] text-thrift-brown/50 hidden lg:block">Carrito</span>
          </Link>

          {/* Auth */}
          <div className="flex items-center gap-2 ml-2 pl-2 border-l border-thrift-brown/15">
            <SignedOut>
              <SignInButton mode="redirect" redirectUrl="/sign-in">
                <button className="text-sm text-thrift-brown hover:text-thrift-green transition font-medium">
                  Iniciar sesión
                </button>
              </SignInButton>
              <SignUpButton mode="redirect" redirectUrl="/sign-up">
                <button className="text-sm bg-thrift-green text-thrift-cream px-4 py-2 rounded-full hover:bg-thrift-green-dark transition font-medium">
                  Registrarse
                </button>
              </SignUpButton>
            </SignedOut>
            <SignedIn>
              <UserMenu />
            </SignedIn>
          </div>
        </div>

      </div>
    </nav>
  );
}
