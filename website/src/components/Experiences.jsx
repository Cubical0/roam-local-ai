import { ArrowUpRight } from "lucide-react";
import SectionHeading from "./SectionHeading";
import { EXPERIENCES } from "../data";

export default function Experiences() {
  return (
    <section id="experiences" className="mx-auto max-w-7xl scroll-mt-20 px-5 py-20 md:px-10 md:py-28">
      <SectionHeading title="Made for the wild">
        From peaceful mountain mornings to nights under the stars, find an experience that stays with you.
      </SectionHeading>

      <div className="grid gap-5 md:grid-cols-3">
        {EXPERIENCES.map((item) => (
          <a key={item.title} href="#contact"
            className="group relative flex min-h-[440px] items-end overflow-hidden rounded-t-[10rem] rounded-b-3xl bg-[#183c2d] lg:min-h-[520px]">
            <img src={item.image} alt="" loading="lazy"
              className="absolute inset-0 h-full w-full object-cover transition-transform duration-700 group-hover:scale-105 motion-reduce:transition-none" />
            <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/25 to-transparent" />

            <div className="relative w-full p-6 text-white lg:p-8">
              <p className="text-sm font-medium text-orange-300">{item.category}</p>
              <h3 className="mt-2 font-serif text-3xl">{item.title}</h3>
              <p className="mt-3 text-sm leading-relaxed text-white/85">{item.description}</p>
              <span className="mt-5 flex items-center justify-between border-t border-white/30 pt-4 text-sm font-semibold">
                Plan this trip <ArrowUpRight size={20} aria-hidden="true" />
              </span>
            </div>
          </a>
        ))}
      </div>
    </section>
  );
}