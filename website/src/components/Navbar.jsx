import { useEffect, useState } from "react";
import { Menu, X } from "lucide-react";
import Logo from "./Logo";
import { NAV_LINKS } from "../data";

export default function Navbar() {
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!open) return;
    const onKey = (e) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <header className="sticky top-0 z-50 border-b border-[#183c2d]/10 bg-[#f7f6f0]/90 backdrop-blur-md">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 md:px-10">
        <Logo className="text-2xl" />

        <div className="hidden gap-10 text-sm font-medium text-[#183c2d] md:flex">
          {NAV_LINKS.map(({ label, href }) => (
            <a key={href} href={href} className="underline-offset-8 hover:underline">{label}</a>
          ))}
        </div>

        <a href="#experiences" className="hidden rounded-full bg-[#183c2d] px-6 py-3 text-sm font-semibold text-white transition-colors hover:bg-[#e77742] md:block">
          Explore trips
        </a>

        <button type="button" onClick={() => setOpen((v) => !v)} className="p-2 text-[#183c2d] md:hidden"
          aria-label={open ? "Close menu" : "Open menu"} aria-expanded={open}>
          {open ? <X /> : <Menu />}
        </button>
      </nav>

      {open && (
        <div className="absolute inset-x-0 top-full bg-[#f7f6f0] px-5 pb-6 shadow-xl md:hidden">
          {NAV_LINKS.map(({ label, href }) => (
            <a key={href} href={href} onClick={() => setOpen(false)}
              className="block border-b border-[#183c2d]/10 py-4 font-serif text-2xl text-[#183c2d]">
              {label}
            </a>
          ))}
        </div>
      )}
    </header>
  );
}