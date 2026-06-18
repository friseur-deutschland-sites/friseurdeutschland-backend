import siteData from "../data/site-data.json";

export default function Hero() {
  const { salon, content, images } = siteData;

  return (
    <section className="relative min-h-[85vh] flex items-center overflow-hidden">
      {images.hero ? (
        <>
          <img src={images.hero} alt={salon.name} className="absolute inset-0 h-full w-full object-cover"/>
          <div className="absolute inset-0 bg-coffee/65"/>
        </>
      ) : (
        <div className="absolute inset-0 bg-coffee"/>
      )}

      {/* Çizgili dekorasyon */}
      <div className="absolute inset-0 opacity-10">
        {[...Array(12)].map((_, i) => (
          <div key={i} className="absolute top-0 bottom-0 w-px bg-cream"
            style={{ left: `${(i + 1) * (100 / 13)}%` }} />
        ))}
      </div>

      <div className="relative z-10 mx-auto max-w-5xl px-8 py-28">
        <div className="flex items-center gap-3 mb-6">
          <div className="h-0.5 w-12 bg-terra"/>
          <span className="text-terra font-body font-bold text-xs uppercase tracking-widest">
            {salon.salonTypeLabel || "Friseursalon"}
          </span>
        </div>
        <h1 className="font-display text-6xl font-black text-cream leading-tight sm:text-8xl">
          {content.welcomeHeading || salon.name}
        </h1>
        {content.welcomeSubtext && (
          <p className="mt-6 max-w-lg text-cream/70 font-body font-light leading-relaxed text-lg">
            {content.welcomeSubtext}
          </p>
        )}
        <div className="mt-10 flex flex-wrap gap-4">
          <a href="/termin"
            className="bg-terra px-10 py-4 font-body font-bold text-sm uppercase tracking-widest text-cream hover:bg-terradark transition-colors">
            {content.appointmentCta || "Termin buchen"}
          </a>
          <a href="/#leistungen"
            className="border-2 border-cream/30 px-10 py-4 font-body font-bold text-sm uppercase tracking-widest text-cream/80 hover:border-cream hover:text-cream transition-colors">
            Preisliste
          </a>
        </div>
      </div>

      {/* Köşe dekorasyon */}
      <div className="absolute bottom-0 right-0 w-48 h-48 border-l-2 border-t-2 border-terra/30"/>
    </section>
  );
}
