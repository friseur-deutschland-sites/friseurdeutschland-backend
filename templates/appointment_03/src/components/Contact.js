import siteData from "../data/site-data.json";

export default function Contact() {
  const { salon, content } = siteData;
  const hours = salon.openingHours || {};
  const hasHours = Object.keys(hours).length > 0;

  return (
    <section id="kontakt" className="bg-coffee py-20">
      <div className="mx-auto max-w-6xl px-6">
        <div className="text-center mb-12">
          <h2 className="font-display text-5xl font-black italic text-cream">
            {content.contactHeading || "Kontakt"}
          </h2>
          <div className="flex items-center justify-center gap-3 mt-3">
            <div className="h-0.5 w-16 bg-terra"/>
          </div>
        </div>
        <div className={`grid gap-8 ${hasHours ? "lg:grid-cols-2" : "max-w-lg mx-auto"}`}>
          <div className="border border-cream/10 p-8">
            <h3 className="font-display text-2xl font-bold italic text-cream mb-6">Anschrift</h3>
            <ul className="space-y-4">
              {salon.address && (
                <li className="flex gap-3 items-start">
                  <div className="h-0.5 w-4 bg-terra mt-2 shrink-0"/>
                  <span className="text-cream/75 font-body font-light">{salon.address}</span>
                </li>
              )}
              {salon.phone && (
                <li className="flex gap-3 items-start">
                  <div className="h-0.5 w-4 bg-terra mt-2 shrink-0"/>
                  <a href={`tel:${salon.phone.replace(/\s/g,"")}`}
                    className="text-cream/75 font-body font-light hover:text-terra transition-colors">
                    {salon.phone}
                  </a>
                </li>
              )}
              {salon.email && (
                <li className="flex gap-3 items-start">
                  <div className="h-0.5 w-4 bg-terra mt-2 shrink-0"/>
                  <a href={`mailto:${salon.email}`}
                    className="text-cream/75 font-body font-light hover:text-terra transition-colors">
                    {salon.email}
                  </a>
                </li>
              )}
            </ul>
          </div>
          {hasHours && (
            <div className="border border-cream/10 p-8">
              <h3 className="font-display text-2xl font-bold italic text-cream mb-6">Öffnungszeiten</h3>
              <ul className="space-y-2">
                {Object.entries(hours).map(([day, time]) => (
                  <li key={day} className="flex justify-between border-b border-cream/5 pb-2">
                    <span className="text-cream/50 text-xs uppercase tracking-wider font-body">{day}</span>
                    <span className="text-cream/80 text-sm font-body">{String(time)}</span>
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
