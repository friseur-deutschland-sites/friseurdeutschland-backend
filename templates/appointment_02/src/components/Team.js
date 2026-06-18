"use client";
import { useState, useEffect } from "react";

const GENDER_LABELS = { damen: "Damen-Spezialistin", herren: "Herren-Spezialist", beide: "Damen & Herren" };

export default function Team() {
  const [staff, setStaff] = useState(null);

  useEffect(() => {
    fetch("/api/staff")
      .then(r => r.json()).then(setStaff).catch(() => setStaff([]));
  }, []);

  if (!staff || staff.length === 0) return null;

  return (
    <section id="team" className="bg-cream py-24">
      <div className="mx-auto max-w-6xl px-6">
        <div className="mb-16 text-center">
          <div className="flex items-center justify-center gap-4 mb-4">
            <div className="h-px w-12 bg-terra/40" />
            <span className="text-terra text-[10px] tracking-[0.5em] uppercase font-body">Team</span>
            <div className="h-px w-12 bg-terra/40" />
          </div>
          <h2 className="font-display text-5xl font-light text-coffee">Unsere Meister</h2>
        </div>
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-3">
          {staff.map(m => (
            <div key={m.id} className="group text-center">
              <div className="relative mx-auto mb-5 inline-block">
                {m.photo_url ? (
                  <img src={m.photo_url} alt={m.name}
                    className="h-40 w-40 object-cover grayscale group-hover:grayscale-0 transition-all duration-500" />
                ) : (
                  <div className="flex h-40 w-40 items-center justify-center bg-sand border border-terra/20">
                    <span className="font-display text-5xl font-light text-terra">{m.name[0]}</span>
                  </div>
                )}
                <div className="absolute -bottom-1 -right-1 h-8 w-8 border border-terra/50 bg-terra/5" />
              </div>
              <h3 className="font-display text-2xl font-light text-coffee">{m.name}</h3>
              <p className="mt-1 text-xs tracking-widest text-terra/70 uppercase">{GENDER_LABELS[m.gender_type]}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
