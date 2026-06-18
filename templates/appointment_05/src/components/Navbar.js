"use client";
import Link from "next/link";
import { useState } from "react";
import siteData from "../data/site-data.json";

export default function Navbar() {
  const { salon, content, images } = siteData;
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-50 bg-cream border-b-2 border-coffee">
      <nav className="mx-auto max-w-7xl px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link href="/" className="flex items-baseline gap-2">
          {images?.logo
            ? <img src={images.logo} alt={salon.name} className="h-9 w-auto max-w-[130px] object-contain"/>
            : <span className="font-display text-2xl text-coffee leading-none">{salon.name}</span>
          }
        </Link>

        {/* Desktop */}
        <div className="hidden md:flex items-center gap-8">
          {[["/#leistungen","Leistungen"],["/#ueber-uns","Über uns"],["/#team","Team"],["/#kontakt","Kontakt"]].map(([href, label]) => (
            <a key={href} href={href}
              className="text-[10px] tracking-widest uppercase text-coffee/40 hover:text-coffee transition-colors font-body">
              {label}
            </a>
          ))}
        </div>

        <Link href="/termin"
          className="hidden md:block bg-coffee text-cream px-6 py-2 text-[10px] uppercase tracking-[0.3em] hover:bg-terradark transition-colors font-body">
          {content.appointmentCta || "Termin"}
        </Link>

        <button onClick={() => setOpen(!open)} className="md:hidden">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            {open
              ? <path d="M6 6l12 12M6 18L18 6" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
              : <path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
            }
          </svg>
        </button>
      </nav>

      {open && (
        <div className="md:hidden border-t-2 border-coffee bg-cream px-6 py-6 flex flex-col gap-4">
          {[["/#leistungen","Leistungen"],["/#ueber-uns","Über uns"],["/#team","Team"],["/#kontakt","Kontakt"]].map(([href, label]) => (
            <a key={href} href={href} onClick={() => setOpen(false)}
              className="text-xs uppercase tracking-widest font-body text-coffee/50">{label}</a>
          ))}
          <Link href="/termin" onClick={() => setOpen(false)}
            className="mt-2 bg-coffee text-cream py-3 text-center text-xs uppercase tracking-widest font-body">
            {content.appointmentCta}
          </Link>
        </div>
      )}
    </header>
  );
}
