import { auth, currentUser } from "@clerk/nextjs/server";
import { MapPin, Star, Pencil } from "lucide-react";
import Link from "next/link";

export default async function ProfilePage() {
  const user = await currentUser();
  if (!user) return null;

  const fullName = `${user.firstName ?? ""} ${user.lastName ?? ""}`.trim() || "Usuario";
  const initials = (user.firstName?.[0] ?? "") + (user.lastName?.[0] ?? "");
  const avatar = user.imageUrl;
  const joinDate = new Date(user.createdAt).toLocaleDateString("es-PA", {
    month: "long",
    year: "numeric",
  });

  return (
    <div className="w-full">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-8 flex items-center justify-between mb-4">
        <div className="flex items-center gap-4">
          {avatar ? (
            <img src={avatar} alt={fullName} className="w-16 h-16 rounded-full object-cover" />
          ) : (
            <div className="w-16 h-16 rounded-full bg-thrift-green flex items-center justify-center text-thrift-cream text-xl font-bold">
              {initials || "U"}
            </div>
          )}
          <div>
            <h2 className="text-lg font-semibold text-thrift-brown">{fullName}</h2>
            <div className="flex items-center gap-1 text-sm text-thrift-brown/60 mt-0.5">
              <MapPin size={13} />
              <span>Panamá</span>
            </div>
            <p className="text-xs text-thrift-brown/50 mt-0.5">Miembro desde {joinDate}</p>
          </div>
        </div>

        <div className="flex items-center gap-6 text-center mr-8">
          <div>
            <div className="flex items-center justify-center gap-1 text-sm font-semibold text-thrift-brown">
              0 <Star size={13} className="text-yellow-400 fill-yellow-400" />
            </div>
            <p className="text-xs text-thrift-brown/50">Rating</p>
          </div>
          <div>
            <p className="text-sm font-semibold text-thrift-brown">0</p>
            <p className="text-xs text-thrift-brown/50">Ventas</p>
          </div>
          <div>
            <p className="text-sm font-semibold text-thrift-brown">0</p>
            <p className="text-xs text-thrift-brown/50">Compras</p>
          </div>
        </div>

        <Link
          href="/dashboard/edit"
          className="flex items-center gap-2 text-sm border border-thrift-brown/15 px-4 py-2 rounded-xl hover:bg-thrift-cream-dark transition text-thrift-brown"
        >
          <Pencil size={14} />
          Editar Perfil
        </Link>
      </div>

      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-12 flex flex-col items-center justify-center text-center">
        <div className="text-6xl mb-4">⭐</div>
        <h3 className="text-base font-semibold text-thrift-brown">Aún no tienes reviews</h3>
        <p className="text-sm text-thrift-brown/50 mt-1">
          Los reviews ayudan a mantener nuestra comunidad confiable y segura
        </p>
      </div>
    </div>
  );
}
