import siteData from "../data/site-data.json";

export default function Footer() {
  const { salon } = siteData;
  return (
    <footer className="bg-coffee border-t-2 border-coffee">
      <div className="mx-auto max-w-7xl px-8 py-8 flex flex-col sm:flex-row items-center justify-between gap-4">
        <span className="font-display text-xl text-cream">{salon.name}</span>
        <div className="flex items-center gap-6 text-[9px] uppercase tracking-widest font-body">
          <a href="/impressum" className="text-cream/30 hover:text-cream transition-colors">Impressum</a>
          <span className="text-cream/10">|</span>
          <a href="/datenschutz" className="text-cream/30 hover:text-cream transition-colors">Datenschutz</a>
        </div>
        <span className="text-cream/20 text-[9px] font-body">© {new Date().getFullYear()}</span>
      </div>
    </footer>
  );
}
