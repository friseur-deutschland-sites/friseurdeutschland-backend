import siteData from "../data/site-data.json";

export default function Contact() {
  const { salon, content } = siteData;
  const hours = salon.openingHours || {};
  const hasHours = Object.keys(hours).length > 0;

  return (
    <section id="kontakt" className="bg-sand border-t-2 border-coffee">
      <div className="mx-auto max-w-7xl">
        <div className="border-b border-coffee/10 px-8 py-10">
          <h2 className="font-display text-5xl text-coffee">
            {content.contactHeading || "Kontakt"}
          </h2>
        </div>
        <div className={`grid ${hasHours ? "md:grid-cols-2" : ""} divide-y md:divide-y-0 md:divide-x divide-coffee/10`}>
          <div className="px-8 py-12">
            <p className="text-[10px] uppercase tracking-[0.4em] text-coffee/30 font-body mb-8">Adresse & Kontakt</p>
            <ul className="space-y-6">
              {salon.address && (
                <li>
                  <p className="text-[9px] uppercase tracking-widest text-coffee/25 font-body mb-1">Adresse</p>
                  <p className="font-display text-xl text-coffee">{salon.address}</p>
                </li>
              )}
              {salon.phone && (
                <li>
                  <p className="text-[9px] uppercase tracking-widest text-coffee/25 font-body mb-1">Telefon</p>
                  <a href={`tel:${salon.phone.replace(/\s/g,"")}`} className="font-display text-xl text-coffee hover:text-terra transition-colors">
                    {salon.phone}
                  </a>
                </li>
              )}
              {salon.email && (
                <li>
                  <p className="text-[9px] uppercase tracking-widest text-coffee/25 font-body mb-1">E-Mail</p>
                  <a href={`mailto:${salon.email}`} className="font-display text-xl text-coffee hover:text-terra transition-colors">
                    {salon.email}
                  </a>
                </li>
              )}
            </ul>
          </div>
          {hasHours && (
            <div className="px-8 py-12">
              <p className="text-[10px] uppercase tracking-[0.4em] text-coffee/30 font-body mb-8">Öffnungszeiten</p>
              <ul className="space-y-3">
                {Object.entries(hours).map(([day, time]) => (
                  <li key={day} className="flex items-baseline justify-between border-b border-coffee/5 pb-3">
                    <span className="font-body text-sm text-coffee/40">{day}</span>
                    <span className="font-display text-sm text-coffee">{String(time)}</span>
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
