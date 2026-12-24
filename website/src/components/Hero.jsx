import { ArrowDown } from "lucide-react";
import { HERO_IMAGE } from "../data";

export default function Hero() {
  return (
    <section className="p-3 md:p-5">
      <div className="relative flex min-h-[560px] h-[calc(100svh-110px)] max-h-[860px] items-end overflow-hidden rounded-3xl bg-[#183c2d]">
        <img src={HERO_IMAGE} alt="Mountain peaks rising above the clouds" fetchPriority="high"
          className="absolute inset-0 h-full w-full object-cover" />
        <div className="absolute inset-0 bg-gradient-to-t from-[#0c241a] via-[#0c241a]/40 to-transparent" />

        <div className="relative grid w-full gap-6 p-6 text-white md:grid-cols-[1.6fr_1fr] md:items-end md:gap-12 md:p-14">
          <h1 className="font-serif text-5xl leading-[0.95] tracking-tight sm:text-7xl lg:text-8xl">
            Jai Ho
          </h1>
          <div>
            <p className="max-w-md text-base leading-relaxed text-white/90 md:text-lg">
              Discover hidden trails, unforgettable stays, and experiences that bring you closer to the outdoors.
            </p>
            <a href="#experiences" className="mt-6 inline-flex items-center gap-3 rounded-full bg-[#e77742] px-7 py-4 font-semibold transition-colors hover:bg-white hover:text-[#183c2d]">
              Explore experiences <ArrowDown size={18} aria-hidden="true" />
            </a>
          </div>
        </div>
      </div>
    </section>
  )}
