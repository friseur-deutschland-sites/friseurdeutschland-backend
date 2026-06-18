import siteData from "../data/site-data.json";

export default function Footer() {
  const { salon, content } = siteData;
  return (
    <footer className="bg-coffee py-12">
      <div className="mx-auto max-w-6xl px-6 flex flex-col sm:flex-row items-center justify-between gap-6">
        <div>
          <p className="font-display text-xl font-medium text-cream">{salon.name}</p>
          {content.footerText && (
            <p className="mt-1 text-xs text-cream/40 font-body">{content.footerText}</p>
          )}
        </div>
        <div className="flex items-center gap-1 text-xs font-body">
          <a href="/impressum" className="text-cream/40 hover:text-terra px-4 py-2 transition-colors">Impressum</a>
          <span className="text-cream/20">·</span>
          <a href="/datenschutz" className="text-cream/40 hover:text-terra px-4 py-2 transition-colors">Datenschutz</a>
        </div>
        <p className="text-xs text-cream/25 font-body">
          © {new Date().getFullYear()} {salon.name}
        </p>
      </div>
    </footer>
  );
}
