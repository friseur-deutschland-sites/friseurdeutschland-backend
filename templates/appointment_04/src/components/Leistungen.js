"use client";
import { useState, useEffect } from "react";
import Link from "next/link";
import siteData from "../data/site-data.json";

const CATS = [
  { key: "damen",  label: "Damen" },
  { key: "herren", label: "Herren" },
  { key: "kinder", label: "Kinder" },
  { key: "unisex", label: "Unisex" },
];

export default function Leistungen() {
  const [services, setServices] = useState(null);
  const [activeTab, setActiveTab] = useState("damen");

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

  const activeList = grouped[activeTab] || [];

  return (
    <section id="leistungen" className="py-24 bg-cream">
      <div className="mx-auto max-w-4xl px-6">
        {/* Başlık */}
        <div className="mb-16">
          <div className="flex items-center gap-3 mb-4">
            <div className="h-px w-8 bg-terra/40"/>
            <span className="text-terra text-[10px] uppercase tracking-[0.5em] font-body">Preise</span>
          </div>
          <h2 className="font-display text-5xl font-medium text-coffee">Leistungen & Preise</h2>
        </div>

        {/* Sekmeler */}
        <div className="flex gap-0 border-b border-coffee/10 mb-10 overflow-x-auto">
          {CATS.filter(c => grouped[c.key]?.length).map(cat => (
            <button key={cat.key} onClick={() => setActiveTab(cat.key)}
              className={`px-6 py-3 text-xs uppercase tracking-widest font-body whitespace-nowrap transition-colors border-b-2 -mb-px ${
                activeTab === cat.key
                  ? "border-terra text-terra"
                  : "border-transparent text-coffee/40 hover:text-coffee/70"
              }`}>
              {cat.label}
            </button>
          ))}
        </div>

        {/* Servisler */}
        {!services ? (
          <div className="flex justify-center py-16">
            <div className="h-6 w-6 animate-spin rounded-full border border-terra border-t-transparent"/>
          </div>
        ) : activeList.length === 0 ? (
          <p className="text-coffee/30 text-sm font-body">Noch keine Leistungen eingetragen.</p>
        ) : (
          <ul>
            {activeList.map(svc => (
              <li key={svc.id}
                className="flex items-center justify-between py-5 border-b border-coffee/8 group">
                <div className="flex items-center gap-4">
                  <div className="h-1 w-1 rounded-full bg-terra/40 group-hover:bg-terra transition-colors"/>
                  <span className="font-body font-light text-coffee text-sm tracking-wide">{svc.name_de}</span>
                </div>
                <div className="flex items-center gap-6 shrink-0">
                  <span className="text-coffee/30 text-xs font-body">{svc.duration_minutes} Min.</span>
                  {svc.price_eur ? (
                    <span className="text-coffee font-body font-medium text-sm min-w-[56px] text-right">
                      {Number(svc.price_eur).toFixed(0)} €
                    </span>
                  ) : (
                    <span className="text-coffee/20 text-xs min-w-[56px] text-right">auf Anfrage</span>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}

        <p className="mt-8 text-coffee/30 text-xs font-body">
          * Preise können je nach Haarlänge und Materialeinsatz variieren.
        </p>

        <div className="mt-12">
          <Link href="/termin"
            className="inline-block bg-terra text-cream px-12 py-4 text-xs uppercase tracking-[0.3em] hover:bg-terradark transition-colors font-body">
            {siteData.content.appointmentCta}
          </Link>
        </div>
      </div>
    </section>
  );
}
