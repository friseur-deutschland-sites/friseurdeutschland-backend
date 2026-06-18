import siteData from "../data/site-data.json";

export default function About() {
  const { salon, images } = siteData;
  const sideImage = images.interior || images.team || images.exterior;

  return (
    <section id="ueber-uns" className="bg-sand py-20">
      <div className="mx-auto max-w-6xl px-6">
        <div className={`grid items-center gap-12 ${sideImage ? "lg:grid-cols-2" : ""}`}>
          <div>
            <div className="flex items-center gap-3 mb-4">
              <div className="h-0.5 w-8 bg-terra"/>
              <span className="text-terra font-body font-bold text-xs uppercase tracking-widest">Über uns</span>
            </div>
            <h2 className="font-display text-4xl font-black text-coffee italic">
              Tradition trifft<br/>Moderne.
            </h2>
            <div className="h-0.5 w-20 bg-terra mt-5 mb-6"/>
            <p className="font-body text-coffee/75 leading-relaxed">{salon.about}</p>
          </div>
          {sideImage ? (
            <div className="relative">
              <div className="absolute -top-3 -left-3 w-full h-full border-2 border-terra/30"/>
              <img src={sideImage} alt={`${salon.name} — Einblick`}
                className="relative z-10 w-full h-80 object-cover"/>
            </div>
          ) : (
            <div className="flex items-center justify-center">
              <svg viewBox="0 0 200 200" width="180" height="180" fill="none">
                <circle cx="100" cy="100" r="90" stroke="#9b2335" strokeWidth="2" strokeDasharray="8 4"/>
                <path d="M70 70 Q100 50 130 70 L130 130 Q100 150 70 130Z"
                  fill="#9b2335" fillOpacity="0.08" stroke="#9b2335" strokeWidth="1.5"/>
                <line x1="60" y1="100" x2="140" y2="100" stroke="#9b2335" strokeWidth="1" strokeDasharray="4 4" opacity="0.4"/>
                <text x="100" y="95" textAnchor="middle" fontSize="36" fontFamily="serif" fontWeight="900" fill="#0f1929">B</text>
                <text x="100" y="115" textAnchor="middle" fontSize="9" fontFamily="sans-serif" letterSpacing="3" fill="#9b2335">BARBERSHOP</text>
              </svg>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
