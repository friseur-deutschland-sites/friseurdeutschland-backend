"use client";
import { useState, useEffect } from "react";
import Link from "next/link";
import siteData from "../data/site-data.json";

// ── SVG İkonları ───────────────────────────────────────────────────────────────

function ScissorsIcon({ size = 40 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" className="text-terra">
      <circle cx="10" cy="10" r="5.5" stroke="currentColor" strokeWidth="1.5"/>
      <circle cx="10" cy="30" r="5.5" stroke="currentColor" strokeWidth="1.5"/>
      <line x1="14.5" y1="13.5" x2="34" y2="33" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <line x1="14.5" y1="26.5" x2="34" y2="7" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
    </svg>
  );
}

function RazorIcon({ size = 40 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" className="text-terra">
      <rect x="8" y="6" width="24" height="28" rx="3" stroke="currentColor" strokeWidth="1.5"/>
      <rect x="13" y="11" width="14" height="8" rx="1.5" stroke="currentColor" strokeWidth="1.2"/>
      <line x1="20" y1="24" x2="20" y2="30" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <line x1="16" y1="27" x2="24" y2="27" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
    </svg>
  );
}

function ChildIcon({ size = 40 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" className="text-terra">
      <circle cx="20" cy="11" r="6" stroke="currentColor" strokeWidth="1.5"/>
      <path d="M9 34c0-6.075 4.925-11 11-11s11 4.925 11 11" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <path d="M26 18l4-4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <path d="M29 14l1.5 1.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
    </svg>
  );
}

function CombIcon({ size = 40 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" className="text-terra">
      <rect x="5" y="12" width="30" height="9" rx="2" stroke="currentColor" strokeWidth="1.5"/>
      <line x1="10" y1="21" x2="10" y2="30" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <line x1="15" y1="21" x2="15" y2="28" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <line x1="20" y1="21" x2="20" y2="30" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <line x1="25" y1="21" x2="25" y2="28" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      <line x1="30" y1="21" x2="30" y2="30" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
    </svg>
  );
}

// ── Saç Uzunluğu Silüeti (Damen için — Bedir sitesinden ilham) ─────────────────

function HairSilhouette() {
  return (
    <div className="hidden lg:block">
      <svg viewBox="0 0 180 320" width="140" height="250" fill="none" className="mx-auto">
        {/* Boyun ve omuzlar */}
        <path d="M80 200 Q80 215 75 225 Q65 235 55 235 L125 235 Q115 235 105 225 Q100 215 100 200Z"
          fill="#c9a252" fillOpacity="0.12" stroke="#c9a252" strokeWidth="0.8"/>
        {/* Kafa */}
        <ellipse cx="90" cy="130" rx="38" ry="42"
          fill="#c9a252" fillOpacity="0.08" stroke="#c9a252" strokeWidth="1"/>
        {/* Yüz detayları */}
        <ellipse cx="79" cy="127" rx="3.5" ry="2" fill="#c9a252" fillOpacity="0.4"/>
        <ellipse cx="101" cy="127" rx="3.5" ry="2" fill="#c9a252" fillOpacity="0.4"/>
        <path d="M82 140 Q90 145 98 140" stroke="#c9a252" strokeWidth="1" strokeLinecap="round" fill="none" opacity="0.4"/>

        {/* KURZ saç çizgisi */}
        <path d="M56 115 Q56 90 70 80 Q80 73 90 73 Q100 73 110 80 Q124 90 124 115"
          stroke="#c9a252" strokeWidth="1.5" strokeDasharray="none" fill="none" strokeLinecap="round"/>
        {/* MITTEL saç çizgisi */}
        <path d="M54 115 Q50 140 52 165 Q54 175 58 182"
          stroke="#c9a252" strokeWidth="1" strokeDasharray="4 3" fill="none" strokeLinecap="round" opacity="0.7"/>
        <path d="M126 115 Q130 140 128 165 Q126 175 122 182"
          stroke="#c9a252" strokeWidth="1" strokeDasharray="4 3" fill="none" strokeLinecap="round" opacity="0.7"/>
        {/* LANG saç çizgisi */}
        <path d="M52 115 Q46 145 45 185 Q44 210 48 230"
          stroke="#c9a252" strokeWidth="1" strokeDasharray="2 4" fill="none" strokeLinecap="round" opacity="0.45"/>
        <path d="M128 115 Q134 145 135 185 Q136 210 132 230"
          stroke="#c9a252" strokeWidth="1" strokeDasharray="2 4" fill="none" strokeLinecap="round" opacity="0.45"/>

        {/* Ölçü çizgileri - sağ taraf */}
        <line x1="138" y1="90" x2="152" y2="90" stroke="#c9a252" strokeWidth="0.8" opacity="0.6"/>
        <line x1="145" y1="165" x2="152" y2="165" stroke="#c9a252" strokeWidth="0.8" opacity="0.5" strokeDasharray="3 2"/>
        <line x1="140" y1="225" x2="152" y2="225" stroke="#c9a252" strokeWidth="0.8" opacity="0.35" strokeDasharray="2 3"/>
        <line x1="152" y1="90" x2="152" y2="225" stroke="#c9a252" strokeWidth="0.8" opacity="0.25"/>

        {/* Etiketler */}
        <text x="155" y="93" fontSize="8" fill="#c9a252" fillOpacity="0.8" fontFamily="serif">Kurz</text>
        <text x="155" y="168" fontSize="8" fill="#c9a252" fillOpacity="0.6" fontFamily="serif">Mittel</text>
        <text x="155" y="228" fontSize="8" fill="#c9a252" fillOpacity="0.45" fontFamily="serif">Lang</text>
      </svg>
    </div>
  );
}

// ── Kategori Sabitleri ─────────────────────────────────────────────────────────

const CATS = [
  { key: "damen",  label: "Damen",  Icon: ScissorsIcon },
  { key: "herren", label: "Herren", Icon: RazorIcon },
  { key: "kinder", label: "Kinder", Icon: ChildIcon },
  { key: "unisex", label: "Unisex", Icon: CombIcon },
];

function priceLabel(svc) {
  if (!svc.price_eur) return null;
  return `${Number(svc.price_eur).toFixed(0)} €`;
}

// ── Ana Bileşen ────────────────────────────────────────────────────────────────

export default function Leistungen() {
  const [services, setServices] = useState(null);
  const [activeTab, setActiveTab] = useState("damen");

  useEffect(() => {
    fetch("/api/services")
      .then(r => r.json()).then(setServices).catch(() => setServices([]));
  }, []);

  const grouped = services
    ? CATS.reduce((acc, cat) => {
        const list = services.filter(s => s.category === cat.key);
        if (list.length) acc[cat.key] = list;
        return acc;
      }, {})
    : {};

  const activeCat = CATS.find(c => c.key === activeTab) || CATS[0];
  const CatIcon = activeCat.Icon;
  const activeServices = grouped[activeTab] || [];

  return (
    <section id="leistungen" className="bg-sand py-24">
      <div className="mx-auto max-w-6xl px-6">

        {/* Başlık */}
        <div className="mb-16 text-center">
          <div className="flex items-center justify-center gap-4 mb-4">
            <div className="h-px w-12 bg-terra/40" />
            <span className="text-terra text-[10px] tracking-[0.5em] uppercase font-body">Exklusiv</span>
            <div className="h-px w-12 bg-terra/40" />
          </div>
          <h2 className="font-display text-5xl font-light text-coffee">Leistungen & Preise</h2>
        </div>

        {/* Kategori sekmeleri */}
        <div className="flex justify-center gap-2 mb-12 flex-wrap">
          {CATS.filter(c => grouped[c.key]?.length).map(cat => (
            <button key={cat.key} onClick={() => setActiveTab(cat.key)}
              className={`px-6 py-2 text-xs tracking-widest uppercase border transition-all duration-300 ${
                activeTab === cat.key
                  ? "border-terra bg-terra text-cream"
                  : "border-coffee/20 text-coffee/50 hover:border-terra/50 hover:text-terra"
              }`}>
              {cat.label}
            </button>
          ))}
        </div>

        {/* İçerik */}
        {!services ? (
          <div className="flex justify-center py-16">
            <div className="h-8 w-8 animate-spin rounded-full border-2 border-terra border-t-transparent" />
          </div>
        ) : (
          <div className="flex gap-16 items-start justify-center">
            {/* Sol — saç silüeti (sadece Damen için) */}
            {activeTab === "damen" && <HairSilhouette />}

            {/* Sağ — Hizmet listesi */}
            <div className="flex-1 max-w-xl">
              {/* Kategori başlığı */}
              <div className="flex items-center gap-4 mb-8">
                <CatIcon size={36} />
                <div>
                  <h3 className="font-display text-3xl font-light text-coffee">{activeCat.label}</h3>
                  <div className="h-px w-full bg-terra/30 mt-2" />
                </div>
              </div>

              {activeServices.length === 0 ? (
                <p className="text-coffee/40 text-sm">Noch keine Leistungen eingetragen.</p>
              ) : (
                <ul className="space-y-0 divide-y divide-coffee/8">
                  {activeServices.map((svc, i) => (
                    <li key={svc.id}
                      className="flex items-center justify-between py-4 group">
                      <div className="flex items-center gap-4">
                        <span className="text-terra/40 font-display text-lg w-6 text-right leading-none">
                          {String(i + 1).padStart(2, "0")}
                        </span>
                        <span className="text-coffee font-body font-light tracking-wide text-sm">
                          {svc.name_de}
                        </span>
                      </div>
                      <div className="flex items-center gap-6 shrink-0">
                        <span className="text-coffee/40 text-xs">{svc.duration_minutes} Min.</span>
                        {priceLabel(svc) ? (
                          <span className="text-terra font-body font-medium text-sm min-w-[56px] text-right">
                            {priceLabel(svc)}
                          </span>
                        ) : (
                          <span className="text-coffee/25 text-xs min-w-[56px] text-right">auf Anfrage</span>
                        )}
                      </div>
                    </li>
                  ))}
                </ul>
              )}

              {/* Fiyat notu */}
              <p className="mt-8 text-coffee/30 text-xs tracking-wide border-t border-coffee/10 pt-6">
                Preise können je nach Haarlänge und Materialeinsatz variieren.
              </p>
            </div>
          </div>
        )}

        {/* CTA */}
        <div className="mt-16 flex items-center justify-center gap-6">
          <div className="h-px w-24 bg-terra/30" />
          <Link href="/termin"
            className="border border-terra px-14 py-4 text-xs uppercase tracking-[0.3em] text-terra hover:bg-terra hover:text-cream transition-colors">
            {siteData.content.appointmentCta}
          </Link>
          <div className="h-px w-24 bg-terra/30" />
        </div>
      </div>
    </section>
  );
}
