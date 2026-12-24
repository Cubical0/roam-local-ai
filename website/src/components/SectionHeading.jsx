export default function SectionHeading({ title, children }) {
  return (
    <div className="mb-10 flex flex-col justify-between gap-5 md:mb-14 md:flex-row md:items-end">
      <h2 className="max-w-2xl font-serif text-4xl leading-tight tracking-tight text-[#183c2d] md:text-6xl">{title}</h2>
      <p className="max-w-sm leading-relaxed text-gray-600">{children}</p>
    </div>
  );
}