import siteData from "../data/site-data.json";

export default function Footer() {
  const { salon, content } = siteData;

  return (
    <footer className="bg-cream border-t border-coffee/10 py-12">
      <div className="mx-auto max-w-6xl px-6 text-center">
        <div className="flex items-center justify-center gap-4 mb-4">
          <div className="h-px w-8 bg-terra/30" />
          <div className="h-1 w-1 rounded-full bg-terra/50" />
          <div className="h-px w-8 bg-terra/30" />
        </div>
        <p className="font-display text-xl font-light tracking-[0.2em] uppercase text-coffee/70">
          {salon.name}
        </p>
        {content.footerText && (
          <p className="mt-2 text-xs tracking-widest text-coffee/30 uppercase">{content.footerText}</p>
        )}
        <div className="mt-6 flex justify-center gap-8 text-xs tracking-widest uppercase">
          <a href="/impressum" className="text-coffee/30 hover:text-terra transition-colors">Impressum</a>
          <a href="/datenschutz" className="text-coffee/30 hover:text-terra transition-colors">Datenschutz</a>
        </div>
        <p className="mt-6 text-[10px] text-coffee/20">
          © {new Date().getFullYear()} {salon.name}
        </p>
      </div>
    </footer>
  );
}
