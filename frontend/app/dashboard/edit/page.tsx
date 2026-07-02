"use client";

import { useUser, useAuth } from "@clerk/nextjs";
import { useState, useEffect } from "react";
import { Camera } from "lucide-react";
import { useRouter } from "next/navigation";

const PROVINCES = ["Panamá", "Chiriquí", "Colón", "Coclé", "Herrera", "Los Santos", "Veraguas", "Darién", "Bocas del Toro", "Panamá Oeste"];
const MONTHS = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"];

export default function EditProfilePage() {
  const { user, isLoaded } = useUser();
  const { getToken, userId } = useAuth();
  const router = useRouter();

  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [phone, setPhone] = useState("");
  const [birthDay, setBirthDay] = useState("");
  const [birthMonth, setBirthMonth] = useState("");
  const [birthYear, setBirthYear] = useState("");
  const [gender, setGender] = useState("");
  const [docType, setDocType] = useState("Cédula");
  const [docNumber, setDocNumber] = useState("");
  const [province, setProvince] = useState("Panamá");
  const [saving, setSaving] = useState(false);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    if (!user || !userId) return;
    setFirstName(user.firstName ?? "");
    setLastName(user.lastName ?? "");

    fetch("http://localhost:8000/api/profile", {
      headers: { "x-clerk-user-id": userId },
    })
      .then((r) => r.json())
      .then((data) => {
        if (data.phone) setPhone(data.phone);
        if (data.gender) setGender(data.gender);
        if (data.birth_date) {
          const [y, m, d] = data.birth_date.split("-");
          setBirthYear(y);
          setBirthMonth(String(parseInt(m)));
          setBirthDay(String(parseInt(d)));
        }
        if (data.doc_type) setDocType(data.doc_type);
        if (data.doc_number) setDocNumber(data.doc_number);
        if (data.province) setProvince(data.province);
        setLoaded(true);
      })
      .catch(() => setLoaded(true));
  }, [user, userId]);

  if (!isLoaded || !loaded) return (
    <div className="flex items-center justify-center py-20 text-sm text-thrift-brown/50">Cargando...</div>
  );

  const email = user?.primaryEmailAddress?.emailAddress ?? "";
  const avatar = user?.imageUrl;
  const initials = (user?.firstName?.[0] ?? "") + (user?.lastName?.[0] ?? "");
  const currentYear = new Date().getFullYear();
  const years = Array.from({ length: 80 }, (_, i) => currentYear - 18 - i);
  const days = Array.from({ length: 31 }, (_, i) => i + 1);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    if (!userId) return;
    setSaving(true);
    try {
      await user?.update({ firstName, lastName });

      let birth_date: string | null = null;
      if (birthYear && birthMonth && birthDay) {
        birth_date = `${birthYear}-${String(birthMonth).padStart(2, "0")}-${String(birthDay).padStart(2, "0")}`;
      }

      await fetch("http://localhost:8000/api/profile", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "x-clerk-user-id": userId,
        },
        body: JSON.stringify({ phone, gender, birth_date, doc_type: docType, doc_number: docNumber, province }),
      });

      router.push("/dashboard");
    } finally {
      setSaving(false);
    }
  }

  const inputClass = "w-full px-3 py-2.5 rounded-xl border border-thrift-brown/15 text-sm focus:outline-none focus:ring-2 focus:ring-thrift-green bg-thrift-cream text-thrift-brown";
  const disabledClass = "w-full px-3 py-2.5 rounded-xl border border-thrift-brown/15 text-sm bg-thrift-cream-dark text-thrift-brown/40 cursor-not-allowed";
  const labelClass = "block text-xs text-thrift-brown/60 mb-1.5";

  return (
    <div className="w-full max-w-lg mx-auto">
      <div className="bg-thrift-cream rounded-2xl border border-thrift-brown/10 p-8">
        <h1 className="text-xl font-semibold text-thrift-brown text-center mb-6">Editar Mis Datos</h1>

        <div className="flex justify-center mb-8">
          <div className="relative">
            {avatar ? (
              <img src={avatar} alt="" className="w-20 h-20 rounded-full object-cover" />
            ) : (
              <div className="w-20 h-20 rounded-full bg-thrift-green flex items-center justify-center text-thrift-cream text-2xl font-bold">
                {initials || "U"}
              </div>
            )}
            <button className="absolute bottom-0 right-0 w-7 h-7 bg-thrift-green rounded-full flex items-center justify-center border-2 border-thrift-cream">
              <Camera size={13} className="text-thrift-cream" />
            </button>
          </div>
        </div>

        <form onSubmit={handleSave} className="space-y-5">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelClass}>Nombre</label>
              <input value={firstName} onChange={(e) => setFirstName(e.target.value)} className={inputClass} />
            </div>
            <div>
              <label className={labelClass}>Apellido</label>
              <input value={lastName} onChange={(e) => setLastName(e.target.value)} className={inputClass} />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelClass}>Celular</label>
              <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+507 6000-0000" className={inputClass} />
            </div>
            <div>
              <label className={labelClass}>Email</label>
              <input value={email} disabled className={disabledClass} />
            </div>
          </div>

          <div>
            <label className={labelClass}>Fecha de Nacimiento</label>
            <div className="grid grid-cols-3 gap-2">
              <select value={birthDay} onChange={(e) => setBirthDay(e.target.value)} className={inputClass}>
                <option value="">Día</option>
                {days.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
              <select value={birthMonth} onChange={(e) => setBirthMonth(e.target.value)} className={inputClass}>
                <option value="">Mes</option>
                {MONTHS.map((m, i) => <option key={i} value={i + 1}>{m}</option>)}
              </select>
              <select value={birthYear} onChange={(e) => setBirthYear(e.target.value)} className={inputClass}>
                <option value="">Año</option>
                {years.map(y => <option key={y} value={y}>{y}</option>)}
              </select>
            </div>
          </div>

          <div>
            <label className={labelClass}>Género</label>
            <div className="flex gap-6">
              {["Hombre", "Mujer"].map((g) => (
                <label key={g} className="flex items-center gap-2 text-sm text-thrift-brown cursor-pointer">
                  <input type="radio" name="gender" value={g} checked={gender === g}
                    onChange={() => setGender(g)} className="accent-thrift-green" />
                  {g}
                </label>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelClass}>Doc. Identidad</label>
              <select value={docType} onChange={(e) => setDocType(e.target.value)} className={inputClass}>
                <option>Cédula</option>
                <option>Pasaporte</option>
                <option>Residencia</option>
              </select>
            </div>
            <div>
              <label className={labelClass}>Núm. de Documento</label>
              <input value={docNumber} onChange={(e) => setDocNumber(e.target.value)} placeholder="Ingresa tu Documento" className={inputClass} />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className={labelClass}>País</label>
              <select disabled className={disabledClass}>
                <option>Panamá</option>
              </select>
            </div>
            <div>
              <label className={labelClass}>Provincia</label>
              <select value={province} onChange={(e) => setProvince(e.target.value)} className={inputClass}>
                {PROVINCES.map(p => <option key={p}>{p}</option>)}
              </select>
            </div>
          </div>

          <div className="flex gap-3 pt-2">
            <button type="submit" disabled={saving}
              className="flex-1 bg-thrift-green text-thrift-cream py-2.5 rounded-xl text-sm font-medium hover:bg-thrift-green-dark transition disabled:opacity-60">
              {saving ? "Guardando..." : "Guardar"}
            </button>
            <button type="button" onClick={() => router.push("/dashboard")}
              className="flex-1 border border-thrift-brown/15 text-thrift-brown-mid py-2.5 rounded-xl text-sm font-medium hover:bg-thrift-cream-dark transition">
              Cancelar
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
