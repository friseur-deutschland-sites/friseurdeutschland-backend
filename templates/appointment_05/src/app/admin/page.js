"use client";
import { useEffect, useState, useCallback } from "react";

const inputCls = "w-full border border-coffee/20 bg-cream px-3 py-2 text-coffee outline-none focus:border-terra";
const btnCls = "bg-terra px-5 py-2.5 text-sm text-cream transition-colors hover:bg-terradark disabled:opacity-40";
const btnSm = "border border-coffee/20 px-3 py-1.5 text-xs text-coffee hover:bg-terra hover:text-cream hover:border-terra transition-colors";

function api(path, key, init = {}) {
  return fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", "x-admin-key": key, ...(init.headers || {}) },
  }).then(async (r) => {
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || "Fehler");
    return data;
  });
}

export default function AdminPage() {
  const [adminKey, setAdminKey] = useState("");
  const [authed, setAuthed] = useState(false);
  const [tab, setTab] = useState("termine");
  const [error, setError] = useState("");

  async function login(e) {
    e.preventDefault(); setError("");
    try {
      await api("/api/admin/settings", adminKey);
      sessionStorage.setItem("adminKey", adminKey);
      setAuthed(true);
    } catch { setError("Falsches Passwort."); }
  }

  useEffect(() => {
    const saved = sessionStorage.getItem("adminKey");
    if (saved) {
      api("/api/admin/settings", saved)
        .then(() => { setAdminKey(saved); setAuthed(true); })
        .catch(() => sessionStorage.removeItem("adminKey"));
    }
  }, []);

  if (!authed) {
    return (
      <main className="mx-auto max-w-sm px-4 py-24">
        <h1 className="text-center font-display text-3xl font-semibold text-coffee">Admin-Bereich</h1>
        <form onSubmit={login} className="mt-8 space-y-4">
          <input type="password" placeholder="Admin-Passwort" value={adminKey}
            onChange={e => setAdminKey(e.target.value)} className={inputCls} autoFocus />
          {error && <p className="text-center text-sm text-red-700">{error}</p>}
          <button className={`${btnCls} w-full`}>Anmelden</button>
        </form>
      </main>
    );
  }

  const tabs = [["termine", "Termine"], ["mitarbeiter", "Mitarbeiter"], ["leistungen", "Leistungen"], ["einstellungen", "Einstellungen"]];

  return (
    <main className="mx-auto max-w-5xl px-4 py-10">
      <h1 className="font-display text-3xl font-semibold text-coffee">Admin-Bereich</h1>
      <div className="mt-6 flex gap-2 border-b border-coffee/15 overflow-x-auto">
        {tabs.map(([id, label]) => (
          <button key={id} onClick={() => setTab(id)}
            className={`whitespace-nowrap px-4 py-2.5 text-sm transition-colors ${tab === id ? "border-b-2 border-terra font-semibold text-coffee" : "text-coffee/60"}`}>
            {label}
          </button>
        ))}
      </div>
      {tab === "termine"       && <TermineTab adminKey={adminKey} />}
      {tab === "mitarbeiter"   && <MitarbeiterTab adminKey={adminKey} />}
      {tab === "leistungen"    && <LeistungenTab adminKey={adminKey} />}
      {tab === "einstellungen" && <EinstellungenTab adminKey={adminKey} />}
    </main>
  );
}

// ── Termine ──────────────────────────────────────────────────────────────────
function TermineTab({ adminKey }) {
  const today = new Date().toISOString().slice(0, 10);
  const [date, setDate] = useState(today);
  const [data, setData] = useState(null);
  const [msg, setMsg] = useState("");

  const load = useCallback(
    () => api(`/api/admin/appointments?date=${date}`, adminKey).then(setData).catch(e => setMsg(e.message)),
    [adminKey, date]
  );
  useEffect(() => { load(); }, [load]);

  async function changeStatus(id, status) {
    if (status === "cancelled" && !confirm("Termin stornieren?")) return;
    try {
      await api("/api/admin/appointments", adminKey, { method: "PATCH", body: JSON.stringify({ id, status }) });
      load();
    } catch (e) { setMsg(e.message); }
  }

  return (
    <div className="mt-8">
      <div className="flex items-center gap-3">
        <input type="date" value={date} onChange={e => setDate(e.target.value)} className={`${inputCls} max-w-xs`} />
      </div>
      {msg && <p className="mt-3 text-sm text-red-700">{msg}</p>}
      {!data ? <p className="mt-6 text-coffee/60">Lädt…</p> : (
        <div className="mt-6 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-coffee/15 text-left text-xs uppercase tracking-wider text-coffee/50">
                <th className="py-2 pr-4">Zeit</th>
                <th className="py-2 pr-4">Name</th>
                <th className="py-2 pr-4">Leistungen</th>
                <th className="py-2 pr-4">Friseur/in</th>
                <th className="py-2 pr-4">Kontakt</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-coffee/10">
              {data.appointments?.sort((a,b) => a.appointment_time.localeCompare(b.appointment_time)).map(appt => (
                <tr key={appt.id} className={appt.status === "cancelled" ? "opacity-40 line-through" : ""}>
                  <td className="py-3 pr-4 font-semibold whitespace-nowrap">
                    {appt.appointment_time?.slice(0,5)} – {appt.appointment_end?.slice(0,5)}
                  </td>
                  <td className="py-3 pr-4">{appt.guest_name}</td>
                  <td className="py-3 pr-4 text-xs text-coffee/70 max-w-xs">
                    {appt.selected_services?.length > 0 ? appt.selected_services.map(s => s.name_de).join(", ") : "—"}
                  </td>
                  <td className="py-3 pr-4 text-xs">{appt.staff?.name || "Beliebig"}</td>
                  <td className="py-3 pr-4 text-xs">{appt.guest_phone || appt.guest_email || "—"}</td>
                  <td className="py-3 pr-4">
                    <span className={`text-xs px-2 py-1 ${
                      appt.status === "confirmed" ? "bg-green-100 text-green-800" :
                      appt.status === "cancelled" ? "bg-red-100 text-red-800" :
                      "bg-sand text-coffee/60"}`}>
                      {appt.status}
                    </span>
                  </td>
                  <td className="py-3 text-right">
                    {appt.status !== "cancelled" && (
                      <button onClick={() => changeStatus(appt.id, "cancelled")} className="text-xs text-red-700 hover:underline">
                        Stornieren
                      </button>
                    )}
                  </td>
                </tr>
              ))}
              {data.appointments?.length === 0 && (
                <tr><td colSpan="7" className="py-8 text-center text-coffee/50">Keine Termine an diesem Tag.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ── Mitarbeiter ───────────────────────────────────────────────────────────────
function MitarbeiterTab({ adminKey }) {
  const [staff, setStaff] = useState([]);
  const [form, setForm] = useState({ name: "", gender_type: "beide", photo_url: "", active: true });
  const [editId, setEditId] = useState(null);
  const [msg, setMsg] = useState("");

  const load = useCallback(
    () => api("/api/admin/staff", adminKey).then(d => setStaff(d.staff || [])).catch(e => setMsg(e.message)),
    [adminKey]
  );
  useEffect(() => { load(); }, [load]);

  async function save(e) {
    e.preventDefault(); setMsg("");
    try {
      if (editId) {
        await api("/api/admin/staff", adminKey, { method: "PATCH", body: JSON.stringify({ id: editId, ...form }) });
      } else {
        await api("/api/admin/staff", adminKey, { method: "POST", body: JSON.stringify(form) });
      }
      setForm({ name: "", gender_type: "beide", photo_url: "", active: true });
      setEditId(null); load();
    } catch (e) { setMsg(e.message); }
  }

  async function remove(id) {
    if (!confirm("Mitarbeiter löschen?")) return;
    try { await api(`/api/admin/staff?id=${id}`, adminKey, { method: "DELETE" }); load(); }
    catch (e) { setMsg(e.message); }
  }

  const GENDER = { damen: "Nur Damen", herren: "Nur Herren", beide: "Damen & Herren" };

  return (
    <div className="mt-8 grid gap-8 lg:grid-cols-2">
      <form onSubmit={save} className="space-y-4">
        <h3 className="font-semibold text-coffee">{editId ? "Mitarbeiter bearbeiten" : "Mitarbeiter hinzufügen"}</h3>
        <div>
          <label className="block text-sm text-coffee/60 mb-1">Name</label>
          <input value={form.name} onChange={e => setForm(p => ({...p, name: e.target.value}))} required className={inputCls} />
        </div>
        <div>
          <label className="block text-sm text-coffee/60 mb-1">Spezialisierung</label>
          <select value={form.gender_type} onChange={e => setForm(p => ({...p, gender_type: e.target.value}))} className={inputCls}>
            {Object.entries(GENDER).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm text-coffee/60 mb-1">Foto-URL (optional)</label>
          <input value={form.photo_url} onChange={e => setForm(p => ({...p, photo_url: e.target.value}))} className={inputCls} placeholder="https://..." />
        </div>
        <label className="flex items-center gap-2 text-sm text-coffee">
          <input type="checkbox" checked={form.active} onChange={e => setForm(p => ({...p, active: e.target.checked}))} />
          Aktiv
        </label>
        {msg && <p className="text-sm text-red-700">{msg}</p>}
        <div className="flex gap-2">
          <button className={btnCls}>{editId ? "Speichern" : "Hinzufügen"}</button>
          {editId && <button type="button" onClick={() => { setEditId(null); setForm({ name: "", gender_type: "beide", photo_url: "", active: true }); }} className={btnSm}>Abbrechen</button>}
        </div>
      </form>

      <div>
        <h3 className="font-semibold text-coffee mb-4">Mitarbeiter ({staff.length})</h3>
        <ul className="divide-y divide-coffee/10">
          {staff.map(m => (
            <li key={m.id} className="flex items-center justify-between py-3">
              <div className="flex items-center gap-3">
                {m.photo_url ? <img src={m.photo_url} alt={m.name} className="h-9 w-9 rounded-full object-cover" /> :
                  <div className="flex h-9 w-9 items-center justify-center rounded-full bg-terra/10"><span className="text-terra font-semibold">{m.name[0]}</span></div>}
                <div>
                  <p className="font-medium text-coffee">{m.name}</p>
                  <p className="text-xs text-coffee/50">{GENDER[m.gender_type]}{!m.active ? " · Inaktiv" : ""}</p>
                </div>
              </div>
              <div className="flex gap-2">
                <button onClick={() => { setEditId(m.id); setForm({ name: m.name, gender_type: m.gender_type, photo_url: m.photo_url || "", active: m.active }); }} className={btnSm}>Bearbeiten</button>
                <button onClick={() => remove(m.id)} className="text-xs text-red-700 hover:underline">Löschen</button>
              </div>
            </li>
          ))}
          {staff.length === 0 && <li className="py-4 text-sm text-coffee/50">Noch keine Mitarbeiter angelegt.</li>}
        </ul>
      </div>
    </div>
  );
}

// ── Leistungen ───────────────────────────────────────────────────────────────
function LeistungenTab({ adminKey }) {
  const [data, setData] = useState(null);
  const [msg, setMsg] = useState("");

  const load = useCallback(
    () => api("/api/admin/services", adminKey).then(setData).catch(e => setMsg(e.message)),
    [adminKey]
  );
  useEffect(() => { load(); }, [load]);

  async function toggle(svcId, isActive, salonSvcId) {
    setMsg("");
    try {
      if (isActive) {
        await api("/api/admin/services", adminKey, {
          method: "POST",
          body: JSON.stringify({ catalog_id: svcId }),
        });
      } else {
        await api("/api/admin/services", adminKey, {
          method: "DELETE",
          body: JSON.stringify({ id: salonSvcId }),
        });
      }
      load();
    } catch (e) { setMsg(e.message); }
  }

  async function updateOverride(salonSvcId, field, value) {
    try {
      await api("/api/admin/services", adminKey, {
        method: "PATCH",
        body: JSON.stringify({ id: salonSvcId, [field]: value }),
      });
    } catch (e) { setMsg(e.message); }
  }

  if (!data) return <p className="mt-8 text-coffee/60">Lädt…</p>;

  const CAT_LABELS = { damen: "Damen", herren: "Herren", kinder: "Kinder", unisex: "Unisex" };
  const cats = ["damen", "herren", "kinder", "unisex"].filter(c => data.catalog.some(s => s.category === c));

  return (
    <div className="mt-8">
      <p className="text-sm text-coffee/60 mb-6">Wählen Sie aus dem Katalog aus, welche Leistungen Ihr Salon anbietet. Sie können Dauer und Preis individuell anpassen.</p>
      {msg && <p className="mb-4 text-sm text-red-700">{msg}</p>}
      {cats.map(cat => (
        <div key={cat} className="mb-8">
          <h3 className="mb-3 border-b border-coffee/10 pb-2 font-display font-semibold text-coffee">{CAT_LABELS[cat] || cat}</h3>
          <div className="space-y-2">
            {data.catalog.filter(s => s.category === cat).map(svc => {
              const salon = data.salon_services.find(ss => ss.catalog_id === svc.id);
              return (
                <div key={svc.id} className={`flex flex-wrap items-center gap-3 border px-4 py-3 ${salon ? "border-terra/30 bg-sand/40" : "border-coffee/10"}`}>
                  <input type="checkbox" checked={!!salon} onChange={e => toggle(svc.id, e.target.checked, salon?.id)} className="accent-terra" />
                  <span className={`flex-1 text-sm ${salon ? "text-coffee font-medium" : "text-coffee/60"}`}>{svc.name_de}</span>
                  {salon && (
                    <>
                      <div className="flex items-center gap-1.5">
                        <input type="number" min="5" step="5"
                          defaultValue={salon.custom_minutes || svc.default_minutes}
                          onBlur={e => updateOverride(salon.id, "custom_minutes", parseInt(e.target.value))}
                          className="w-16 border border-coffee/20 bg-cream px-2 py-1 text-center text-sm" />
                        <span className="text-xs text-coffee/50">Min.</span>
                      </div>
                      <div className="flex items-center gap-1.5">
                        <input type="number" min="0" step="0.5"
                          defaultValue={salon.price_eur || ""}
                          placeholder="Preis"
                          onBlur={e => updateOverride(salon.id, "price_eur", e.target.value || null)}
                          className="w-20 border border-coffee/20 bg-cream px-2 py-1 text-center text-sm" />
                        <span className="text-xs text-coffee/50">€</span>
                      </div>
                    </>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}

// ── Einstellungen ──────────────────────────────────────────────────────────────
function EinstellungenTab({ adminKey }) {
  const [s, setS] = useState(null);
  const [smsAvailable, setSmsAvailable] = useState(false);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    api("/api/admin/settings", adminKey).then(d => { setS(d.settings); setSmsAvailable(d.smsAvailable); });
  }, [adminKey]);

  if (!s) return <p className="mt-8 text-coffee/60">Lädt…</p>;

  async function save(e) {
    e.preventDefault(); setMsg("");
    try {
      await api("/api/admin/settings", adminKey, { method: "PUT", body: JSON.stringify(s) });
      setMsg("✓ Gespeichert");
    } catch (err) { setMsg(err.message); }
  }

  const DAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"];

  return (
    <form onSubmit={save} className="mt-8 max-w-lg space-y-6">

      <fieldset className="space-y-3 border border-coffee/10 p-5">
        <legend className="text-sm font-semibold text-coffee px-1">Termindauer</legend>
        <label className="flex items-center gap-3 text-sm text-coffee">
          <input type="checkbox" checked={s.allow_service_selection}
            onChange={e => setS({...s, allow_service_selection: e.target.checked})} className="accent-terra" />
          Kunden können Leistungen selbst wählen
        </label>
        {!s.allow_service_selection && (
          <label className="block">
            <span className="mb-1 block text-sm text-coffee/60">Durchschnittliche Termindauer (Minuten)</span>
            <input type="number" min="15" step="5" value={s.avg_appointment_minutes || 60} className={inputCls}
              onChange={e => setS({...s, avg_appointment_minutes: parseInt(e.target.value)})} />
          </label>
        )}
        <label className="block">
          <span className="mb-1 block text-sm text-coffee/60">Zeitraster für Terminslots (Minuten)</span>
          <select value={s.slot_interval_minutes || 15} className={inputCls}
            onChange={e => setS({...s, slot_interval_minutes: parseInt(e.target.value)})}>
            {[10, 15, 20, 30].map(v => <option key={v} value={v}>{v} Minuten</option>)}
          </select>
        </label>
        <label className="block">
          <span className="mb-1 block text-sm text-coffee/60">Max. Vorlaufzeit (Tage)</span>
          <input type="number" min="1" value={s.max_advance_days || 30} className={inputCls}
            onChange={e => setS({...s, max_advance_days: parseInt(e.target.value)})} />
        </label>
      </fieldset>

      <fieldset className="space-y-3 border border-coffee/10 p-5">
        <legend className="text-sm font-semibold text-coffee px-1">Öffnungszeiten</legend>
        <p className="text-xs text-coffee/50">Format: "09:00–18:00" oder "Ruhetag"</p>
        {DAYS.map(day => (
          <div key={day} className="flex items-center gap-3">
            <span className="w-28 text-sm text-coffee/70">{day}</span>
            <input value={(s.opening_hours || {})[day] || ""}
              onChange={e => setS({...s, opening_hours: {...(s.opening_hours||{}), [day]: e.target.value}})}
              className={`${inputCls} text-sm`} placeholder="Ruhetag" />
          </div>
        ))}
      </fieldset>

      <fieldset className="space-y-3 border border-coffee/10 p-5">
        <legend className="text-sm font-semibold text-coffee px-1">Bestätigung</legend>
        <label className="block">
          <span className="mb-1 block text-sm text-coffee/60">Bestätigungsmethode</span>
          <select value={s.verification_method || "email"} className={inputCls}
            onChange={e => setS({...s, verification_method: e.target.value})}>
            <option value="email">E-Mail-Code</option>
            <option value="sms" disabled={!smsAvailable}>SMS-Code {smsAvailable ? "" : "(noch nicht eingerichtet)"}</option>
          </select>
        </label>
      </fieldset>

      <div className="flex items-center gap-4">
        <button className={btnCls}>Einstellungen speichern</button>
        {msg && <span className="text-sm text-coffee/70">{msg}</span>}
      </div>
    </form>
  );
}
