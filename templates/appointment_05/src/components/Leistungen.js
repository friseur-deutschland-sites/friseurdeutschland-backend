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
    <section id="leistungen" className="py-0 bg-cream">
      <div className="mx-auto max-w-7xl">
        {/* Başlık — full width bar */}
        <div className="border-b-2 border-coffee px-8 py-10 flex items-end justify-between gap-6 flex-wrap">
          <h2 className="font-display text-5xl md:text-6xl text-coffee leading-none">
            Leistungen<br/>& Preise
          </h2>
          <p className="text-coffee/30 text-xs uppercase tracking-widest font-body max-w-xs">
            Alle Preise inkl. MwSt. — Abweichungen je nach Haarlänge möglich.
          </p>
        </div>

        {/* Kategori sekmesi — sidebar */}
        <div className="flex border-b-2 border-coffee overflow-x-auto">
          {CATS.filter(c => grouped[c.key]?.length).map((cat, i, arr) => (
            <button key={cat.key} onClick={() => setActiveTab(cat.key)}
              className={`flex-1 min-w-[80px] px-6 py-4 text-[10px] uppercase tracking-widest font-body transition-colors border-r-2 border-coffee ${
                i === arr.filter(c => grouped[c.key]?.length).length - 1 ? "border-r-0" : ""
              } ${activeTab === cat.key ? "bg-coffee text-cream" : "bg-cream text-coffee/40 hover:text-coffee"}`}>
              {cat.label}
            </button>
          ))}
        </div>

        {/* Tablo */}
        <div className="px-8 py-0">
          {!services ? (
            <div className="py-20 flex justify-center">
              <div className="h-5 w-5 animate-spin rounded-full border border-coffee border-t-transparent"/>
            </div>
          ) : activeList.length === 0 ? (
            <p className="py-12 text-coffee/30 text-sm font-body">Noch keine Leistungen eingetragen.</p>
          ) : (
            <table className="w-full">
              <tbody>
                {activeList.map((svc, i) => (
                  <tr key={svc.id} className="border-b border-coffee/8 group hover:bg-sand transition-colors">
                    <td className="py-5 pr-4 w-8">
                      <span className="font-body text-[10px] text-coffee/20">{String(i+1).padStart(2,"0")}</span>
                    </td>
                    <td className="py-5">
                      <span className="font-display text-lg text-coffee">{svc.name_de}</span>
                    </td>
                    <td className="py-5 text-right text-coffee/30 text-xs font-body w-24">
                      {svc.duration_minutes} Min.
                    </td>
                    <td className="py-5 text-right w-24">
                      {svc.price_eur ? (
                        <span className="font-body font-medium text-coffee">
                          {Number(svc.price_eur).toFixed(0)} €
                        </span>
                      ) : (
                        <span className="text-coffee/20 text-xs font-body">–</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Alt CTA çubuğu */}
        <div className="border-t-2 border-coffee px-8 py-8 flex items-center gap-6">
          <Link href="/termin"
            className="bg-coffee text-cream px-10 py-4 text-[10px] uppercase tracking-[0.4em] hover:bg-terradark transition-colors font-body">
            {siteData.content.appointmentCta}
          </Link>
          <span className="text-coffee/20 text-xs font-body hidden sm:inline">Jetzt Termin sichern</span>
        </div>
      </div>
    </section>
  );
}
