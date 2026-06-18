import siteData from "../data/site-data.json";

const links = [
  { href: "/#ueber-uns", label: "Über uns" },
  { href: "/#leistungen", label: "Leistungen" },
  { href: "/#team", label: "Team" },
  { href: "/#kontakt", label: "Kontakt" },
];

function BarberPole({ size = 20 }) {
  return (
    <svg width={size} height={size * 2.5} viewBox="0 0 20 50" fill="none">
      <rect x="4" y="0" width="12" height="50" rx="6" fill="white" stroke="#0f1929" strokeWidth="1"/>
      <clipPath id="pole-clip">
        <rect x="4" y="0" width="12" height="50" rx="6"/>
      </clipPath>
      <g clipPath="url(#pole-clip)">
        <rect x="4" y="0" width="4" height="50" fill="#9b2335"/>
        <rect x="12" y="0" width="4" height="50" fill="#9b2335"/>
        <animateTransform attributeName="transform" type="translate" values="0,0;0,-16" dur="2s" repeatCount="indefinite"/>
      </g>
      <rect x="2" y="0" width="16" height="4" rx="2" fill="#0f1929"/>
      <rect x="2" y="46" width="16" height="4" rx="2" fill="#0f1929"/>
    </svg>
  );
}

export default function Navbar() {
  return (
    <header className="sticky top-0 z-50 bg-cream/98 border-b-2 border-coffee shadow-sm">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-3">
        <div className="flex items-center gap-3">
          <BarberPole size={12} />
          {siteData.images?.logo ? (
            <a href="/"><img src={siteData.images.logo} alt={siteData.salon.name} className="h-9 w-auto max-w-[120px] object-contain"/></a>
          ) : (
            <div>
              <a href="/" className="font-display text-xl font-bold text-coffee tracking-tight">
                {siteData.salon.name}
              </a>
              <p className="text-[9px] uppercase tracking-widest text-terra font-body">
                {siteData.salon.salonTypeLabel || "Friseursalon"}
              </p>
            </div>
          )}
        </div>
        <ul className="hidden items-center gap-6 text-xs tracking-wider md:flex font-body">
          {links.map((link) => (
            <li key={link.href}>
              <a href={link.href}
                className="uppercase text-coffee/70 hover:text-terra transition-colors font-bold">
                {link.label}
              </a>
            </li>
          ))}
          <li>
            <a href="/termin"
              className="bg-terra px-6 py-2.5 uppercase text-cream font-bold tracking-wider hover:bg-terradark transition-colors">
              Termin buchen
            </a>
          </li>
        </ul>
      </nav>
    </header>
  );
}
