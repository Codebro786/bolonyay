import { motion } from "motion/react";
import { useId } from "react";
import { SPRING } from "../lib/motion";

/** iOS-style segmented control: the selected thumb slides with the shared spring. */
export function Segmented<T extends string>({ value, onChange, options, label }: {
  value: T; onChange: (v: T) => void; options: { value: T; label: string; lang?: string }[]; label: string;
}) {
  const id = useId();
  return (
    <div className="seg" role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o.value} type="button" aria-pressed={value === o.value} onClick={() => onChange(o.value)} lang={o.lang}>
          {value === o.value && <motion.span layoutId={`seg-${id}`} className="seg-thumb" transition={SPRING} />}
          {o.label}
        </button>
      ))}
    </div>
  );
}
