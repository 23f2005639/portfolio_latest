import { useEffect, type CSSProperties } from "react";
import { Clip, heading, ink, Links, PaletteSwitcher, Stat, useReveal } from "@/App";
import { ArrowLeft, ArrowRight, ArrowUpRight, GitHub } from "@/components/icons";
import { work, type Project } from "@/work";

const SITE = "https://www.shreyascloud.tech";

// title, description and canonical URL for this page (index.html holds the home page's)
function useMeta(p: Project) {
  useEffect(() => {
    const url = `${SITE}/work/${p.slug}`;
    document.title = `${p.name} · Shreyas Namdeo`;
    document.querySelector('meta[name="description"]')?.setAttribute("content", p.text);
    document.querySelector('link[rel="canonical"]')?.setAttribute("href", url);
    document.querySelector('meta[property="og:url"]')?.setAttribute("content", url);
    document.querySelector('meta[property="og:title"]')?.setAttribute("content", `${p.name} · Shreyas Namdeo`);
    document.querySelector('meta[property="og:description"]')?.setAttribute("content", p.text);
  }, [p]);
}

export default function ProjectPage({ project: p }: { project: Project }) {
  useMeta(p);
  useReveal();
  const i = work.indexOf(p);
  const next = work[(i + 1) % work.length];
  return (
    <>
      <main className="mx-auto max-w-5xl px-4 pb-20 sm:px-6" style={{ "--accent": p.accent } as CSSProperties}>
        <header className="flex items-center justify-between gap-4 py-6 text-sm">
          <a href="/#work" className="inline-flex min-h-6 items-center gap-1.5 underline-offset-4 hover:underline">
            <ArrowLeft className="size-4" /> Shreyas Namdeo
          </a>
          <div className="hidden sm:block"><Links name="Links" /></div>
        </header>

        <section className="border-t border-rule pt-10">
          <span className="font-mono text-sm" style={{ color: ink(p.accent) }}>0{i + 1}</span>
          <div className="mt-2 grid gap-6 sm:grid-cols-[1fr_auto] sm:items-end">
            <div>
              <h1 className="text-4xl font-bold leading-[0.95] tracking-tighter sm:text-6xl">{p.name}</h1>
              <p className="mt-5 max-w-prose text-lg">{p.text}</p>
            </div>
            <p className="sm:text-right">
              <Stat project={p} className="text-5xl sm:text-6xl" />
              <span className="mt-1 block text-sm text-muted">{p.caption}</span>
            </p>
          </div>
          <p className="mt-6 font-mono text-xs text-muted">{p.tags}</p>
          <a href={p.href} className="mt-2 inline-flex items-center gap-1.5 break-all font-mono text-xs underline underline-offset-4 hover:decoration-2" style={{ color: ink(p.accent) }}>
            <GitHub className="size-3.5 shrink-0" />
            {p.href.replace("https://", "")}
            <ArrowUpRight className="size-3 shrink-0" />
          </a>
        </section>

        {/* the explainer first: it says how it works; the screen recording shows it working */}
        <div className="mt-10 grid gap-8">
          {p.explainer && (
            <figure>
              <Clip {...p.explainer} />
              <figcaption className="mt-2 text-sm text-muted">How it works</figcaption>
            </figure>
          )}
          {p.clip && (
            <figure>
              <Clip {...p.clip} />
              <figcaption className="mt-2 text-sm text-muted">{p.explainer ? "The real thing" : "How it works"}</figcaption>
            </figure>
          )}
        </div>

        <section data-reveal className="mt-16 grid gap-x-10 gap-y-3 sm:grid-cols-[12rem_1fr]">
          <h2 className={heading}>The problem</h2>
          <p className="max-w-prose text-lg">{p.problem}</p>
        </section>

        <section data-reveal className="mt-14 grid gap-x-10 gap-y-3 sm:grid-cols-[12rem_1fr]">
          <h2 className={heading}>How it works</h2>
          <ol className="max-w-prose space-y-4">
            {p.how.map((step, n) => (
              <li key={step} className="grid grid-cols-[2rem_1fr]">
                <span className="font-mono text-sm leading-7" style={{ color: ink(p.accent) }}>{n + 1}</span>
                <span>{step}</span>
              </li>
            ))}
          </ol>
        </section>

        <section data-reveal className="mt-14 grid gap-x-10 gap-y-3 sm:grid-cols-[12rem_1fr]">
          <h2 className={heading}>Numbers</h2>
          <dl className="grid grid-cols-2 gap-6 sm:grid-cols-4">
            {p.numbers.map(([value, label]) => (
              <div key={label} className="border-t border-rule pt-3">
                <dt className="sr-only">{label}</dt>
                <dd className="text-3xl font-bold tabular-nums tracking-tight">{value}</dd>
                <dd aria-hidden="true" className="mt-1 text-sm text-muted">{label}</dd>
              </div>
            ))}
          </dl>
        </section>

        <section data-reveal className="mt-14 grid gap-x-10 gap-y-3 sm:grid-cols-[12rem_1fr]">
          <h2 className={heading}>My part</h2>
          <div className="max-w-prose space-y-4 text-lg">
            <p>{p.part}</p>
            {p.note && <p className="text-base text-muted">{p.note}</p>}
          </div>
        </section>

        <nav aria-label="More work" className="mt-20 flex flex-wrap justify-between gap-4 border-t border-rule pt-6">
          <a href="/#work" className="inline-flex items-center gap-1.5 underline-offset-4 hover:underline"><ArrowLeft className="size-4" /> All work</a>
          <a href={`/work/${next.slug}`} className="group inline-flex items-center gap-2 text-xl font-bold tracking-tight underline-offset-4 hover:underline">
            Next: {next.name} <ArrowRight className="size-5 transition-transform group-hover:translate-x-0.5" />
          </a>
        </nav>
      </main>
      <PaletteSwitcher />
      <div className="scroll-progress" aria-hidden="true" />
    </>
  );
}
