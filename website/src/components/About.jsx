import { Star } from "lucide-react";
import SectionHeading from "./SectionHeading";
import { TESTIMONIALS } from "../data";

export default function About() {
  return (
    <section id="about" className="scroll-mt-20 bg-[#ebeade] py-20 md:py-28">
      <div className="mx-auto max-w-7xl px-5 md:px-10">
        <SectionHeading title="Stories from the trail">
          What our adventurers said after coming home.
        </SectionHeading>

        <ul className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {TESTIMONIALS.map(({ name, rating, review }, i) => {
            const featured = i === 0;
            return (
              <li key={name} className={`flex flex-col justify-between gap-8 rounded-3xl p-7 md:p-9 ${featured ? "bg-[#183c2d] text-white md:col-span-2" : "bg-white text-[#183c2d]"}`}>
                <div>
                  <div className="flex gap-1 text-[#e77742]" role="img" aria-label={`${rating} out of 5 stars`}>
                    {Array.from({ length: 5 }, (_, s) => (
                      <Star key={s} size={18} fill={s < rating ? "currentColor" : "none"} />
                    ))}
                  </div>
                  <blockquote className={`mt-5 leading-relaxed ${featured ? "font-serif text-2xl md:text-4xl" : ""}`}>
                    “{review}”
                  </blockquote>
                </div>
                <p className="font-semibold">{name}</p>
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}