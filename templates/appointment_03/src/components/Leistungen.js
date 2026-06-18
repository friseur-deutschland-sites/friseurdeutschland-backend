"use client";
import { useState, useEffect } from "react";
import Link from "next/link";
import siteData from "../data/site-data.json";

const CATS = [
  { key: "herren", label: "Herren" },
  { key: "damen",  label: "Damen" },
  { key: "kinder", label: "Kinder" },
  { key: "unisex", label: "Unisex" },
];

export default function Leistungen() {
  const [services, setServices] = useState(null);

  useEffect(() => {
    fetch("/api/services").then(r => r.json()).then(setServices).catch(() => setServices([]));
  }, []);

  const grouped = services
    ? CATS.reduce((acc, cat) => {
        const list = services.filter(s => s.category === cat.key);
        if (list.length) acc[cat.key] = list;
        return acc;
      }, {})
    : {};

  return (
    <section id="leistungen" className="bg-cream py-20">
      <div className="mx-auto max-w-6xl px-6">
        {/* Başlık */}
        <div className="text-center mb-12">
          <h2 className="font-display text-5xl font-black italic text-coffee">Unsere Preise</h2>
          <div className="flex items-center justify-center gap-3 mt-3">
            <div className="h-0.5 w-16 bg-terra"/>
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path d="M10 2 L12 8 L18 8 L13 12 L15 18 L10 14 L5 18 L7 12 L2 8 L8 8Z" fill="#9b2335" fillOpacity="0.3" stroke="#9b2335" strokeWidth="1"/>
            </svg>
            <div className="h-0.5 w-16 bg-terra"/>
          </div>
        </div>

        {/* Preistabelle */}
        {!services ? (
          <p className="text-center text-coffee/50 py-12">Wird geladen…</p>
        ) : (
          <div className="grid gap-8 lg:grid-cols-2">
            {CATS.filter(c => grouped[c.key]?.length).map(cat => (
              <div key={cat.key} className="border-2 border-coffee">
                {/* Kategori başlığı */}
                <div className="bg-coffee px-6 py-3 flex items-center justify-between">
                  <h3 className="font-display text-2xl font-black italic text-cream">
                    {cat.label}
                  </h3>
                  <div className="h-0.5 w-8 bg-terra"/>
                </div>
                {/* Hizmetler */}
                <div className="divide-y divide-coffee/10">
                  {grouped[cat.key].map(svc => (
                    <div key={svc.id} className="flex items-center justify-between px-6 py-3">
                      <div className="flex items-center gap-3">
                        <span className="text-terra text-lg font-body">—</span>
                        <span className="font-body text-coffee text-sm">{svc.name_de}</span>
                      </div>
                      <div className="flex items-center gap-4 shrink-0">
                        <span className="text-coffee/40 text-xs font-body">{svc.duration_minutes}&apos;</span>
                        {svc.price_eur ? (
                          <span className="font-body font-bold text-coffee min-w-[48px] text-right">
                            {Number(svc.price_eur).toFixed(0)} €
                          </span>
                        ) : (
                          <span className="text-coffee/30 text-xs min-w-[48px] text-right">auf Anfrage</span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        <p className="mt-6 text-center text-coffee/40 text-xs font-body">
          * Preise je nach Haarlänge und Materialeinsatz. Alle Preise inkl. MwSt.
        </p>

        <div className="mt-10 text-center">
          <Link href="/termin"
            className="inline-block bg-terra px-12 py-4 font-body font-bold text-sm uppercase tracking-widest text-cream hover:bg-terradark transition-colors">
            {siteData.content.appointmentCta}
          </Link>
        </div>
      </div>
    </section>
  );
}
