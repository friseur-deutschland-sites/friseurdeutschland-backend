import siteData from "../data/site-data.json";

function FernDecor() {
  return (
    <svg width="80" height="120" viewBox="0 0 80 120" fill="none" className="text-terra opacity-20">
      <path d="M40 115 Q40 60 40 10" stroke="currentColor" strokeWidth="1.2"/>
      {[20,35,50,65,80].map((y, i) => (
        <>
          <path key={`l${i}`} d={`M40 ${y} Q28 ${y-8} 18 ${y-3}`} stroke="currentColor" strokeWidth="1" fill="currentColor" fillOpacity="0.15"/>
          <path key={`r${i}`} d={`M40 ${y} Q52 ${y-8} 62 ${y-3}`} stroke="currentColor" strokeWidth="1" fill="currentColor" fillOpacity="0.15"/>
        </>
      ))}
    </svg>
  );
}

export default function About() {
  const { salon, content, images } = siteData;
  const about = salon.about || "Willkommen in unserem Salon.";
  return (
    <section id="ueber-uns" className="py-24 bg-sand">
      <div className="mx-auto max-w-6xl px-6">
        <div className="grid gap-16 lg:grid-cols-2 items-center">
          {/* Görsel */}
          <div className="relative">
            {images.about ? (
              <img src={images.about} alt="Salon" className="w-full aspect-[4/5] object-cover"/>
            ) : (
              <div className="aspect-[4/5] bg-terra/8 flex items-center justify-center">
                <FernDecor />
              </div>
            )}
            {/* Offset border frame */}
            <div className="absolute -bottom-4 -right-4 w-full h-full border border-terra/20 -z-10"/>
          </div>

          {/* Metin */}
          <div>
            <div className="flex items-center gap-3 mb-6">
              <div className="h-px w-8 bg-terra/50"/>
              <span className="text-terra text-[10px] uppercase tracking-[0.5em] font-body">Über uns</span>
            </div>
            <h2 className="font-display text-5xl font-medium text-coffee mb-8 leading-tight">
              {salon.tagline || "Ihr Salon, Ihre Natürlichkeit"}
            </h2>
            <div className="space-y-4 text-coffee/65 font-body font-light leading-relaxed">
              {about.split("\n\n").map((p, i) => <p key={i}>{p}</p>)}
            </div>
            {salon.styleLevel && (
              <div className="mt-10 flex items-center gap-4">
                <div className="h-px w-8 bg-terra/30"/>
                <span className="text-xs uppercase tracking-widest text-terra font-body">{salon.salonTypeLabel}</span>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
