"use client";
import Link from "next/link";
import { useState } from "react";
import siteData from "../data/site-data.json";

function LeafIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" className="text-terra">
      <path d="M9 2 C9 2 3 6 3 11 C3 14.3 5.7 17 9 17 C12.3 17 15 14.3 15 11 C15 6 9 2 9 2Z"
        fill="currentColor" fillOpacity="0.15" stroke="currentColor" strokeWidth="1"/>
      <path d="M9 2 L9 17" stroke="currentColor" strokeWidth="0.8" strokeLinecap="round" opacity="0.5"/>
      <path d="M9 8 L6 5" stroke="currentColor" strokeWidth="0.7" strokeLinecap="round" opacity="0.4"/>
      <path d="M9 11 L12 8" stroke="currentColor" strokeWidth="0.7" strokeLinecap="round" opacity="0.4"/>
    </svg>
  );
}

export default function Navbar() {
  const { salon, content, images } = siteData;
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-50 bg-cream/95 backdrop-blur-sm border-b border-coffee/8">
      <nav className="mx-auto max-w-6xl px-6 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2">
          <LeafIcon />
          {images?.logo
            ? <img src={images.logo} alt={salon.name} className="h-9 w-auto max-w-[120px] object-contain"/>
            : <span className="font-display text-xl text-coffee tracking-wide">{salon.name}</span>
          }
        </Link>

        {/* Desktop nav */}
        <div className="hidden md:flex items-center gap-8">
          {["leistungen", "ueber-uns", "team", "kontakt"].map((id, i) => {
            const labels = ["Leistungen", "Über uns", "Team", "Kontakt"];
            return (
              <a key={id} href={`/#${id}`}
                className="text-xs tracking-widest uppercase text-coffee/50 hover:text-terra transition-colors font-body">
                {labels[i]}
              </a>
            );
          })}
        </div>

        <Link href="/termin"
          className="hidden md:block bg-terra/10 border border-terra/30 text-terra hover:bg-terra hover:text-cream transition-colors px-6 py-2 text-xs tracking-widest uppercase font-body">
          {content.appointmentCta || "Termin buchen"}
        </Link>

        <button className="md:hidden text-coffee/60 hover:text-coffee" onClick={() => setOpen(!open)}>
          <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
            <path d="M3 6h16M3 11h16M3 16h16" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
          </svg>
        </button>
      </nav>

      {open && (
        <div className="md:hidden bg-cream border-t border-coffee/8 px-6 py-4 flex flex-col gap-3">
          {["leistungen", "ueber-uns", "team", "kontakt"].map((id, i) => {
            const labels = ["Leistungen", "Über uns", "Team", "Kontakt"];
            return (
              <a key={id} href={`/#${id}`} onClick={() => setOpen(false)}
                className="text-xs uppercase tracking-widest text-coffee/50 font-body">{labels[i]}</a>
            );
          })}
          <Link href="/termin" onClick={() => setOpen(false)}
            className="mt-2 text-center bg-terra text-cream py-2 text-xs uppercase tracking-widest font-body">
            {content.appointmentCta}
          </Link>
        </div>
      )}
    </header>
  );
}
