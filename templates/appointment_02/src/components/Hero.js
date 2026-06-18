import siteData from "../data/site-data.json";

export default function Hero() {
  const { salon, content, images } = siteData;

  return (
    <section className="relative flex min-h-screen items-center justify-center overflow-hidden">
      {images.hero ? (
        <>
          <img src={images.hero} alt={salon.name}
            className="absolute inset-0 h-full w-full object-cover" />
          <div className="absolute inset-0 bg-cream/75" />
        </>
      ) : (
        <div className="absolute inset-0">
          <div className="absolute inset-0 bg-cream" />
          {/* Dekoratif altın çizgiler */}
          <div className="absolute left-8 top-0 bottom-0 w-px bg-gradient-to-b from-transparent via-terra/30 to-transparent" />
          <div className="absolute right-8 top-0 bottom-0 w-px bg-gradient-to-b from-transparent via-terra/30 to-transparent" />
          <div className="absolute left-12 top-0 bottom-0 w-px bg-gradient-to-b from-transparent via-terra/10 to-transparent" />
          <div className="absolute right-12 top-0 bottom-0 w-px bg-gradient-to-b from-transparent via-terra/10 to-transparent" />
        </div>
      )}

      <div className="relative z-10 mx-auto max-w-4xl px-8 py-32 text-center">
        {/* Üst dekoratif çizgi */}
        <div className="flex items-center justify-center gap-4 mb-8">
          <div className="h-px w-16 bg-terra/60" />
          <span className="text-terra text-xs tracking-[0.5em] uppercase font-body">
            {salon.salonTypeLabel || "Friseursalon"}
          </span>
          <div className="h-px w-16 bg-terra/60" />
        </div>

        <h1 className="font-display text-6xl font-light text-coffee leading-none tracking-wide sm:text-8xl">
          {content.welcomeHeading || salon.name}
        </h1>

        {content.welcomeSubtext && (
          <p className="mx-auto mt-8 max-w-lg text-coffee/50 font-body font-light tracking-wide leading-relaxed">
            {content.welcomeSubtext}
          </p>
        )}

        {/* Alt dekoratif çizgi */}
        <div className="flex items-center justify-center gap-4 mt-10">
          <div className="h-px w-8 bg-terra/40" />
          <div className="h-1 w-1 rounded-full bg-terra" />
          <div className="h-px w-8 bg-terra/40" />
        </div>

        <div className="mt-12 flex items-center justify-center gap-6">
          <a href="/termin"
            className="border border-terra bg-terra px-12 py-4 text-xs uppercase tracking-[0.3em] text-cream hover:bg-terradark hover:border-terradark transition-colors">
            {content.appointmentCta || "Termin buchen"}
          </a>
          <a href="/#leistungen"
            className="border border-coffee/20 px-12 py-4 text-xs uppercase tracking-[0.3em] text-coffee/70 hover:border-terra hover:text-terra transition-colors">
            Leistungen
          </a>
        </div>
      </div>

      {/* Alt ok */}
      <div className="absolute bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center gap-2 text-terra/40">
        <span className="text-[9px] tracking-[0.4em] uppercase font-body">Entdecken</span>
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" className="animate-bounce">
          <path d="M8 3v10M3 9l5 5 5-5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
        </svg>
      </div>
    </section>
  );
}
