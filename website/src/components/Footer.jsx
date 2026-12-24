import { ArrowUpRight } from "lucide-react";
import Logo from "./Logo";
import { NAV_LINKS } from "../data";

export default function Footer() {
  return (
    <footer id="contact" className="scroll-mt-20 p-3 md:p-5">
      <div className="relative overflow-hidden rounded-3xl bg-[#e77742] px-6 py-16 text-[#102a1f] md:px-16 md:py-24">
        <div aria-hidden="true" className="absolute -right-24 -top-24 h-96 w-96 rounded-full border border-current opacity-20" />
        <div aria-hidden="true" className="absolute -right-10 -top-10 h-64 w-64 rounded-full border border-current opacity-20" />
        <div className="relative">
          <h2 className="max-w-3xl font-serif text-5xl leading-none tracking-tight md:text-8xl">The outdoors is calling.</h2>
          <p className="mt-6 max-w-md leading-relaxed">
            Take a break from the everyday. Find your people, pack your bags and discover somewhere new.
          </p>
          <a href="mailto:hello@roamlocal.com" className="mt-8 inline-flex items-center gap-3 rounded-full bg-[#183c2d] px-7 py-4 font-semibold text-white transition-colors hover:bg-white hover:text-[#183c2d]">
            Plan your escape <ArrowUpRight size={19} aria-hidden="true" />
          </a>
        </div>
      </div>

      <div className="mx-auto flex max-w-7xl flex-col gap-8 px-3 py-10 md:flex-row md:items-center md:justify-between md:px-5">
        <Logo className="text-3xl" />
        <nav aria-label="Footer" className="flex flex-wrap gap-6 text-sm text-[#183c2d]">
          {NAV_LINKS.map(({ label, href }) => (
            <a key={href} href={href} className="hover:underline">{label}</a>
          ))}
        </nav>
        <p className="text-sm text-gray-600">© {new Date().getFullYear()} Roam Local</p>
      </div>
    </footer>
  );
}