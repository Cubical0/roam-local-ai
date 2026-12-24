import { Compass } from "lucide-react";

export default function Logo({ className = "" }) {
  return (
    <a href="/" className={`flex items-center gap-2 font-bold tracking-tight text-[#183c2d] ${className}`}>
      <Compass size={26} aria-hidden="true" />
      <span>roam<span className="text-[#e77742]">local.</span></span>
    </a>
  );
}