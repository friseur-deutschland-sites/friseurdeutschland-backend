import siteData from "../data/site-data.json";

export default function Contact() {
  const { salon, content } = siteData;
  const hours = salon.openingHours || {};
  const hasHours = Object.keys(hours).length > 0;

  return (
    <section id="kontakt" className="bg-sand py-24">
      <div className="mx-auto max-w-6xl px-6">
        <div className="mb-16 text-center">
          <div className="flex items-center justify-center gap-4 mb-4">
            <div className="h-px w-12 bg-terra/40" />
            <span className="text-terra text-[10px] tracking-[0.5em] uppercase font-body">Kontakt</span>
            <div className="h-px w-12 bg-terra/40" />
          </div>
          <h2 className="font-display text-5xl font-light text-coffee">
            {content.contactHeading || "Kontakt & Anfahrt"}
          </h2>
        </div>

        <div className={`grid gap-8 ${hasHours ? "lg:grid-cols-2" : "max-w-lg mx-auto"}`}>
          {/* Adres */}
          <div className="border border-coffee/10 p-10">
            <h3 className="font-display text-2xl font-light text-coffee mb-8">So finden Sie uns</h3>
            <ul className="space-y-6">
              {salon.address && (
                <li className="flex gap-4 items-start">
                  <div className="w-px h-12 bg-terra/30 mt-1 shrink-0" />
                  <div>
                    <p className="text-[9px] tracking-[0.4em] uppercase text-terra/70 mb-1">Adresse</p>
                    <p className="text-coffee/80 font-light">{salon.address}</p>
                  </div>
                </li>
              )}
              {salon.phone && (
                <li className="flex gap-4 items-start">
                  <div className="w-px h-12 bg-terra/30 mt-1 shrink-0" />
                  <div>
                    <p className="text-[9px] tracking-[0.4em] uppercase text-terra/70 mb-1">Telefon</p>
                    <a href={`tel:${salon.phone.replace(/\s/g,"")}`}
                      className="text-coffee/80 font-light hover:text-terra transition-colors">
                      {salon.phone}
                    </a>
                  </div>
                </li>
              )}
              {salon.email && (
                <li className="flex gap-4 items-start">
                  <div className="w-px h-12 bg-terra/30 mt-1 shrink-0" />
                  <div>
                    <p className="text-[9px] tracking-[0.4em] uppercase text-terra/70 mb-1">E-Mail</p>
                    <a href={`mailto:${salon.email}`}
                      className="text-coffee/80 font-light hover:text-terra transition-colors">
                      {salon.email}
                    </a>
                  </div>
                </li>
              )}
            </ul>
          </div>

          {/* Saatler */}
          {hasHours && (
            <div className="border border-coffee/10 p-10">
              <h3 className="font-display text-2xl font-light text-coffee mb-8">Öffnungszeiten</h3>
              <ul className="space-y-3">
                {Object.entries(hours).map(([day, time]) => (
                  <li key={day} className="flex justify-between items-center border-b border-coffee/5 pb-3">
                    <span className="text-xs uppercase tracking-widest text-coffee/50">{day}</span>
                    <span className="font-body font-light text-sm text-coffee/80">{String(time)}</span>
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
