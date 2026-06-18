import siteData from "../data/site-data.json";

function BotanicDecor() {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none">
      {/* Sol üst fern */}
      <svg className="absolute -top-8 -left-8 opacity-6 text-terra" width="280" height="280" viewBox="0 0 280 280" fill="none">
        <path d="M60 260 Q60 180 100 120 Q130 75 180 60" stroke="currentColor" strokeWidth="1.5" fill="none"/>
        {[0,1,2,3,4,5].map(i => (
          <path key={i}
            d={`M${60 + i*20} ${260 - i*25} Q${60+i*20-18} ${255-i*25-12} ${60+i*20-30} ${250-i*25}`}
            stroke="currentColor" strokeWidth="1" fill="currentColor" fillOpacity="0.08"/>
        ))}
        {[0,1,2,3,4,5].map(i => (
          <path key={`r${i}`}
            d={`M${60+i*20} ${260-i*25} Q${60+i*20+18} ${255-i*25-12} ${60+i*20+30} ${250-i*25}`}
            stroke="currentColor" strokeWidth="1" fill="currentColor" fillOpacity="0.08"/>
        ))}
      </svg>
      {/* Sağ alt fern */}
      <svg className="absolute -bottom-8 -right-8 rotate-180 opacity-6 text-terra" width="220" height="220" viewBox="0 0 280 280" fill="none">
        <path d="M60 260 Q60 180 100 120 Q130 75 180 60" stroke="currentColor" strokeWidth="1.5" fill="none"/>
        {[0,1,2,3,4].map(i => (
          <path key={i}
            d={`M${60 + i*22} ${260 - i*28} Q${60+i*22-16} ${255-i*28-10} ${60+i*22-28} ${250-i*28}`}
            stroke="currentColor" strokeWidth="1" fill="currentColor" fillOpacity="0.07"/>
        ))}
      </svg>
    </div>
  );
}

export default function Hero() {
  const { salon, content, images } = siteData;
  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden bg-cream">
      {images.hero ? (
        <>
          <img src={images.hero} alt={salon.name} className="absolute inset-0 h-full w-full object-cover"/>
          <div className="absolute inset-0 bg-cream/80"/>
        </>
      ) : (
        <BotanicDecor />
      )}

      <div className="relative z-10 text-center px-8 max-w-3xl mx-auto py-32">
        {/* Üst dekor */}
        <div className="flex items-center justify-center gap-3 mb-10">
          <div className="h-px w-20 bg-terra/30"/>
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none" className="text-terra">
            <circle cx="7" cy="7" r="2.5" fill="currentColor" fillOpacity="0.4"/>
            <circle cx="7" cy="7" r="5.5" stroke="currentColor" strokeWidth="0.8" strokeOpacity="0.3"/>
          </svg>
          <div className="h-px w-20 bg-terra/30"/>
        </div>

        <h1 className="font-display text-6xl sm:text-8xl font-medium text-coffee leading-none tracking-tight">
          {content.welcomeHeading || salon.name}
        </h1>

        {content.welcomeSubtext && (
          <p className="mt-8 text-coffee/50 font-body font-light text-lg leading-relaxed max-w-lg mx-auto">
            {content.welcomeSubtext}
          </p>
        )}

        <div className="mt-14 flex flex-col sm:flex-row items-center justify-center gap-4">
          <a href="/termin"
            className="w-full sm:w-auto bg-terra text-cream px-12 py-4 text-xs uppercase tracking-[0.3em] hover:bg-terradark transition-colors font-body">
            {content.appointmentCta || "Termin buchen"}
          </a>
          <a href="/#leistungen"
            className="w-full sm:w-auto border border-coffee/20 text-coffee/60 px-12 py-4 text-xs uppercase tracking-[0.3em] hover:border-terra hover:text-terra transition-colors font-body">
            Leistungen
          </a>
        </div>

        {/* Alt dekor ok */}
        <div className="mt-20 flex flex-col items-center gap-2 text-coffee/25">
          <div className="h-12 w-px bg-gradient-to-b from-transparent to-terra/30"/>
          <svg width="12" height="12" viewBox="0 0 12 12" fill="none" className="text-terra animate-bounce">
            <path d="M6 1v10M1 7l5 5 5-5" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
      </div>
    </section>
  );
}
