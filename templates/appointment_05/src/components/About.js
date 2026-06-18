import siteData from "../data/site-data.json";

export default function About() {
  const { salon, images } = siteData;
  const about = salon.about || "Willkommen in unserem Salon.";
  const lines = about.split("\n\n");
  return (
    <section id="ueber-uns" className="bg-sand border-t-2 border-coffee">
      <div className="mx-auto max-w-7xl grid md:grid-cols-2 min-h-[60vh]">
        {/* Görsel */}
        <div className="relative border-r-2 border-coffee overflow-hidden min-h-64">
          {images.about ? (
            <img src={images.about} alt="Salon"
              className="absolute inset-0 h-full w-full object-cover grayscale"/>
          ) : (
            <div className="absolute inset-0 flex items-center justify-center">
              <svg width="120" height="120" viewBox="0 0 120 120" fill="none" className="text-coffee">
                <circle cx="60" cy="60" r="58" stroke="currentColor" strokeWidth="1.5" opacity="0.1"/>
                <circle cx="60" cy="60" r="40" stroke="currentColor" strokeWidth="1" opacity="0.08"/>
                <path d="M40 60 Q50 40 60 60 Q70 80 80 60" stroke="currentColor" strokeWidth="1.5" opacity="0.15" fill="none" strokeLinecap="round"/>
                <path d="M35 70 Q47.5 50 60 70 Q72.5 90 85 70" stroke="currentColor" strokeWidth="1" opacity="0.1" fill="none" strokeLinecap="round"/>
                <text x="60" y="100" textAnchor="middle" fontSize="10" fill="currentColor" fillOpacity="0.15" fontFamily="serif" letterSpacing="4">SALON</text>
              </svg>
            </div>
          )}
          <div className="absolute top-6 left-6 text-[9px] uppercase tracking-[0.4em] text-coffee/30 font-body border border-coffee/10 px-2 py-1">
            Über uns
          </div>
        </div>

        {/* Metin */}
        <div className="flex flex-col justify-center px-10 md:px-16 py-16">
          <h2 className="font-display text-5xl md:text-6xl text-coffee leading-none mb-10">
            {salon.tagline || "Unser Salon, Ihr Stil"}
          </h2>
          <div className="space-y-5 text-coffee/60 font-body font-light leading-relaxed text-base">
            {lines.map((p, i) => <p key={i}>{p}</p>)}
          </div>
          {salon.salonTypeLabel && (
            <div className="mt-10 border-t border-coffee/10 pt-6 text-[10px] uppercase tracking-[0.4em] text-coffee/30 font-body">
              {salon.salonTypeLabel}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
