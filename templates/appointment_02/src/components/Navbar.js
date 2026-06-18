import siteData from "../data/site-data.json";

const links = [
  { href: "/#ueber-uns", label: "Über uns" },
  { href: "/#leistungen", label: "Leistungen" },
  { href: "/#team", label: "Team" },
  { href: "/#kontakt", label: "Kontakt" },
];

export default function Navbar() {
  return (
    <header className="sticky top-0 z-50 border-b border-terra/20 bg-cream/95 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <a href="/" className="flex items-center gap-3">
          {siteData.images?.logo ? (
            <img src={siteData.images.logo} alt={siteData.salon.name} className="h-10 w-auto max-w-[130px] object-contain"/>
          ) : (
            <span className="font-display text-2xl font-light tracking-[0.15em] text-coffee uppercase">
              {siteData.salon.name}
            </span>
          )}
        </a>
        <ul className="hidden items-center gap-8 text-xs tracking-widest md:flex">
          {links.map((link) => (
            <li key={link.href}>
              <a href={link.href}
                className="text-coffee/60 uppercase hover:text-terra transition-colors">
                {link.label}
              </a>
            </li>
          ))}
          <li>
            <a href="/termin"
              className="border border-terra px-6 py-2.5 text-terra uppercase tracking-widest hover:bg-terra hover:text-cream transition-colors">
              Termin buchen
            </a>
          </li>
        </ul>
      </nav>
    </header>
  );
}
