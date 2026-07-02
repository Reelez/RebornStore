"use client";

import { useUser, useClerk } from "@clerk/nextjs";
import { useRouter } from "next/navigation";
import { useState, useRef, useEffect } from "react";
import { User, LogOut, Settings } from "lucide-react";

export default function UserMenu() {
  const { user } = useUser();
  const { signOut } = useClerk();
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  if (!user) return null;

  const avatar = user.imageUrl;
  const initials = (user.firstName?.[0] ?? "") + (user.lastName?.[0] ?? "");
  const fullName = `${user.firstName ?? ""} ${user.lastName ?? ""}`.trim() || "Usuario";
  const email = user.primaryEmailAddress?.emailAddress ?? "";

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((v) => !v)}
        className="w-9 h-9 rounded-full overflow-hidden border-2 border-thrift-brown/20 hover:border-thrift-green transition focus:outline-none"
      >
        {avatar ? (
          <img src={avatar} alt={fullName} className="w-full h-full object-cover" />
        ) : (
          <div className="w-full h-full bg-thrift-green flex items-center justify-center text-thrift-cream text-sm font-bold">
            {initials || "U"}
          </div>
        )}
      </button>

      {open && (
        <div className="absolute right-0 mt-2 w-56 bg-thrift-cream rounded-2xl shadow-lg border border-thrift-brown/10 py-2 z-50">
          <div className="px-4 py-3 border-b border-thrift-brown/10">
            <p className="text-sm font-semibold text-thrift-brown truncate">{fullName}</p>
            <p className="text-xs text-thrift-brown/50 truncate mt-0.5">{email}</p>
          </div>

          <div className="py-1">
            <button
              onClick={() => { setOpen(false); router.push("/dashboard"); }}
              className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-thrift-brown hover:bg-thrift-cream-dark transition"
            >
              <User size={15} className="text-thrift-brown/40" />
              Mi perfil
            </button>
            <button
              onClick={() => { setOpen(false); router.push("/dashboard/edit"); }}
              className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-thrift-brown hover:bg-thrift-cream-dark transition"
            >
              <Settings size={15} className="text-thrift-brown/40" />
              Configuración
            </button>
          </div>

          <div className="border-t border-thrift-brown/10 py-1">
            <button
              onClick={() => signOut(() => router.push("/"))}
              className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-red-500 hover:bg-red-50 transition"
            >
              <LogOut size={15} />
              Cerrar sesión
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
