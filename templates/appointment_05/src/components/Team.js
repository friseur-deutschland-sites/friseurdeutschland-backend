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
    <section id="team" className="bg-cream border-t-2 border-coffee">
      <div className="mx-auto max-w-7xl">
        <div className="border-b border-coffee/15 px-8 py-10">
          <h2 className="font-display text-5xl text-coffee">Das Team</h2>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 divide-x divide-y divide-coffee/10">
          {staff.map(m => (
            <div key={m.id} className="group overflow-hidden">
              {m.photo_url ? (
                <div className="aspect-square overflow-hidden">
                  <img src={m.photo_url} alt={m.name}
                    className="h-full w-full object-cover grayscale group-hover:grayscale-0 transition-all duration-500"/>
                </div>
              ) : (
                <div className="aspect-square bg-sand flex items-center justify-center">
                  <span className="font-display text-6xl text-coffee/10">{m.name[0]}</span>
                </div>
              )}
              <div className="p-5 border-t border-coffee/10">
                <p className="font-display text-lg text-coffee">{m.name}</p>
                <p className="text-[10px] uppercase tracking-widest text-coffee/30 font-body mt-1">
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
