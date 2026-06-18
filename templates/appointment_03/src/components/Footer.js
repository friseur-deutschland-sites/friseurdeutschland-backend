import siteData from "../data/site-data.json";

export default function Footer() {
  const { salon, content } = siteData;
  return (
    <footer className="bg-terra py-10">
      <div className="mx-auto max-w-6xl px-6 text-center">
        <p className="font-display text-2xl font-black italic text-cream">{salon.name}</p>
        {content.footerText && (
          <p className="mt-2 text-sm text-cream/70 font-body">{content.footerText}</p>
        )}
        <div className="mt-5 flex justify-center gap-8 text-xs uppercase tracking-widest font-body font-bold">
          <a href="/impressum" className="text-cream/70 hover:text-cream transition-colors">Impressum</a>
          <a href="/datenschutz" className="text-cream/70 hover:text-cream transition-colors">Datenschutz</a>
        </div>
        <p className="mt-4 text-xs text-cream/40 font-body">
          © {new Date().getFullYear()} {salon.name}. Alle Rechte vorbehalten.
        </p>
      </div>
    </footer>
  );
}
