import siteData from "../data/site-data.json";

export default function Hero() {
  const { salon, content, images } = siteData;
  return (
    <section className="relative min-h-screen flex flex-col">
      {/* Üst çubuk */}
      <div className="bg-coffee text-cream px-6 py-2 flex items-center justify-between text-[10px] uppercase tracking-[0.3em] font-body">
        <span>{salon.salonTypeLabel || "Friseursalon"}</span>
        <span className="text-cream/30">— {new Date().getFullYear()}</span>
      </div>

      {/* Ana hero */}
      <div className="flex-1 grid md:grid-cols-2 min-h-0">
        {/* Sol — büyük metin */}
        <div className="flex flex-col justify-center px-8 md:px-16 py-20 border-r-0 md:border-r-2 border-coffee">
          <p className="text-[10px] uppercase tracking-[0.5em] text-coffee/30 font-body mb-6">
            Willkommen
          </p>
          <h1 className="font-display text-6xl sm:text-7xl lg:text-8xl text-coffee leading-none">
            {content.welcomeHeading || salon.name}
          </h1>
          {content.welcomeSubtext && (
            <p className="mt-8 text-coffee/50 font-body font-light text-base leading-relaxed max-w-sm">
              {content.welcomeSubtext}
            </p>
          )}
          <div className="mt-12 flex flex-col sm:flex-row gap-3">
            <a href="/termin"
              className="bg-coffee text-cream px-10 py-4 text-[10px] uppercase tracking-[0.4em] hover:bg-terradark transition-colors font-body text-center">
              {content.appointmentCta || "Termin buchen"}
            </a>
            <a href="/#leistungen"
              className="border-2 border-coffee text-coffee px-10 py-4 text-[10px] uppercase tracking-[0.4em] hover:bg-coffee hover:text-cream transition-colors font-body text-center">
              Leistungen
            </a>
          </div>
        </div>

        {/* Sağ — görsel veya tipografik dolgu */}
        <div className="hidden md:flex relative overflow-hidden bg-sand items-center justify-center min-h-64">
          {images.hero ? (
            <img src={images.hero} alt={salon.name} className="absolute inset-0 h-full w-full object-cover grayscale contrast-110"/>
          ) : (
            <div className="select-none text-center px-12">
              <p className="font-display text-[160px] leading-none text-coffee/5 tracking-tighter">
                {salon.name.charAt(0)}
              </p>
              <div className="absolute inset-0 flex flex-col items-center justify-end pb-12 gap-1">
                {["Schneiden","Färben","Styling","Pflege"].map(s => (
                  <span key={s} className="font-display text-sm text-coffee/20 tracking-[0.3em] uppercase">{s}</span>
                ))}
              </div>
            </div>
          )}
          {/* Köşe etiketi */}
          <div className="absolute bottom-6 right-6 text-[9px] uppercase tracking-[0.4em] text-coffee/20 font-body">
            {salon.address?.split(",")[1]?.trim() || "Deutschland"}
          </div>
        </div>
      </div>

      {/* Alt bilgi çubuğu */}
      <div className="border-t-2 border-coffee bg-cream px-6 py-3 flex items-center gap-8 text-[9px] uppercase tracking-widest font-body text-coffee/30 overflow-x-auto">
        {salon.phone && <span>{salon.phone}</span>}
        {salon.address && <span>{salon.address}</span>}
        {salon.email && <span>{salon.email}</span>}
      </div>
    </section>
  );
}
