import type { LucideIcon } from "lucide-react";

interface Section {
  heading: string;
  body: string;
}

export function InfoPage({
  icon: Icon,
  title,
  intro,
  sections,
}: {
  icon: LucideIcon;
  title: string;
  intro: string;
  sections: Section[];
}) {
  return (
    <div className="mx-auto max-w-3xl px-4 py-14 sm:px-6 lg:px-8">
      <div className="mb-10 flex flex-col items-center gap-3 text-center">
        <span className="flex size-12 items-center justify-center rounded-full bg-champagne/70 text-gold-deep">
          <Icon className="size-5" />
        </span>
        <h1 className="font-display text-3xl font-semibold text-brown-deep sm:text-4xl">{title}</h1>
        <p className="max-w-xl text-sm text-muted-foreground">{intro}</p>
      </div>

      <div className="flex flex-col gap-6">
        {sections.map((s) => (
          <div
            key={s.heading}
            className="rounded-xl border border-border/70 bg-card p-6 transition-all duration-200 hover:-translate-y-0.5 hover:border-gold/40 hover:shadow-md"
          >
            <h2 className="font-display mb-2 text-lg font-semibold text-brown-deep">{s.heading}</h2>
            <p className="text-sm leading-relaxed text-muted-foreground">{s.body}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
