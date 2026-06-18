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
    <section id="team" className="bg-sand py-20">
      <div className="mx-auto max-w-6xl px-6">
        <div className="text-center mb-12">
          <h2 className="font-display text-5xl font-black italic text-coffee">Das Team</h2>
          <div className="flex items-center justify-center gap-3 mt-3">
            <div className="h-0.5 w-16 bg-terra"/>
          </div>
        </div>
        <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {staff.map(m => (
            <div key={m.id} className="border-2 border-coffee overflow-hidden">
              {m.photo_url ? (
                <img src={m.photo_url} alt={m.name} className="h-64 w-full object-cover grayscale"/>
              ) : (
                <div className="h-64 bg-coffee flex items-center justify-center">
                  <span className="font-display text-7xl font-black italic text-cream/30">{m.name[0]}</span>
                </div>
              )}
              <div className="bg-cream px-5 py-4 flex items-center justify-between">
                <div>
                  <p className="font-display text-xl font-bold italic text-coffee">{m.name}</p>
                  <p className="text-xs uppercase tracking-widest text-terra font-body">{GENDER_LABELS[m.gender_type]}</p>
                </div>
                <div className="h-8 w-0.5 bg-terra"/>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
