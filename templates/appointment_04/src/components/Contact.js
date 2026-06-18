import siteData from "../data/site-data.json";

export default function Contact() {
  const { salon, content } = siteData;
  const hours = salon.openingHours || {};
  const hasHours = Object.keys(hours).length > 0;

  return (
    <section id="kontakt" className="py-24 bg-cream">
      <div className="mx-auto max-w-6xl px-6">
        <div className="mb-16">
          <div className="flex items-center gap-3 mb-4">
            <div className="h-px w-8 bg-terra/40"/>
            <span className="text-terra text-[10px] uppercase tracking-[0.5em] font-body">Kontakt</span>
          </div>
          <h2 className="font-display text-5xl font-medium text-coffee">
            {content.contactHeading || "Besuchen Sie uns"}
          </h2>
        </div>

        <div className={`grid gap-16 ${hasHours ? "lg:grid-cols-2" : "max-w-lg"}`}>
          <div>
            <h3 className="font-body text-xs uppercase tracking-widest text-coffee/40 mb-6">Anschrift</h3>
            <ul className="space-y-5">
              {salon.address && (
                <li className="flex gap-4">
                  <div className="h-px w-4 bg-terra/40 mt-3 shrink-0"/>
                  <span className="text-coffee/70 font-body font-light leading-relaxed">{salon.address}</span>
                </li>
              )}
              {salon.phone && (
                <li className="flex gap-4">
                  <div className="h-px w-4 bg-terra/40 mt-3 shrink-0"/>
                  <a href={`tel:${salon.phone.replace(/\s/g,"")}`}
                    className="text-coffee/70 font-body font-light hover:text-terra transition-colors">
                    {salon.phone}
                  </a>
                </li>
              )}
              {salon.email && (
                <li className="flex gap-4">
                  <div className="h-px w-4 bg-terra/40 mt-3 shrink-0"/>
                  <a href={`mailto:${salon.email}`}
                    className="text-coffee/70 font-body font-light hover:text-terra transition-colors">
                    {salon.email}
                  </a>
                </li>
              )}
            </ul>
          </div>
          {hasHours && (
            <div>
              <h3 className="font-body text-xs uppercase tracking-widest text-coffee/40 mb-6">Öffnungszeiten</h3>
              <ul className="space-y-3">
                {Object.entries(hours).map(([day, time]) => (
                  <li key={day} className="flex justify-between">
                    <span className="text-coffee/40 text-sm font-body font-light">{day}</span>
                    <span className="text-coffee/70 text-sm font-body">{String(time)}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
