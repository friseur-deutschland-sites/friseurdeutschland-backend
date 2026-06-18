import siteData from "../data/site-data.json";

export default function About() {
  const { salon, images } = siteData;
  const sideImage = images.interior || images.team || images.exterior;

  return (
    <section id="ueber-uns" className="bg-cream py-24">
      <div className="mx-auto max-w-6xl px-6">
        <div className={`grid items-center gap-16 ${sideImage ? "lg:grid-cols-2" : "max-w-3xl mx-auto"}`}>
          <div>
            <div className="flex items-center gap-4 mb-6">
              <div className="h-px w-12 bg-terra/40" />
              <span className="text-terra text-[10px] tracking-[0.5em] uppercase font-body">Über uns</span>
            </div>
            <h2 className="font-display text-5xl font-light text-coffee leading-tight">
              Ihr Salon.<br />Ihr Stil.
            </h2>
            <div className="h-px w-16 bg-terra/50 mt-6 mb-8" />
            <p className="font-body font-light text-coffee/70 leading-loose tracking-wide">
              {salon.about}
            </p>
          </div>
          {sideImage && (
            <div className="relative">
              <div className="absolute -inset-3 border border-terra/15 -z-0" />
              <img src={sideImage} alt={`${salon.name} — Einblick`}
                className="relative z-10 h-96 w-full object-cover" />
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
