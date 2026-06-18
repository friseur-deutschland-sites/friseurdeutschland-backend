"use client";
import { useState, useEffect } from "react";

const GENDER_LABELS = { damen: "Damen", herren: "Herren", beide: "Damen & Herren" };

export default function Team() {
  const [staff, setStaff] = useState(null);
  useEffect(() => {
    fetch("/api/staff").then(r => r.json()).then(setStaff).catch(() => setStaff([]));
  }, []);

  if (!staff || staff.length === 0) return null;

  return (
    <section id="team" className="py-24 bg-sand">
      <div className="mx-auto max-w-6xl px-6">
        <div className="mb-16">
          <div className="flex items-center gap-3 mb-4">
            <div className="h-px w-8 bg-terra/40"/>
            <span className="text-terra text-[10px] uppercase tracking-[0.5em] font-body">Unser Team</span>
          </div>
          <h2 className="font-display text-5xl font-medium text-coffee">Ihr Stylist-Team</h2>
        </div>
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-3">
          {staff.map(m => (
            <div key={m.id} className="group">
              {m.photo_url ? (
                <div className="overflow-hidden aspect-[3/4]">
                  <img src={m.photo_url} alt={m.name}
                    className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"/>
                </div>
              ) : (
                <div className="aspect-[3/4] bg-coffee/5 flex items-center justify-center">
                  <span className="font-display text-8xl font-medium text-terra/20">{m.name[0]}</span>
                </div>
              )}
              <div className="mt-4">
                <p className="font-display text-xl font-medium text-coffee">{m.name}</p>
                <p className="text-xs uppercase tracking-widest text-terra font-body mt-1">
                  {GENDER_LABELS[m.gender_type]}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
