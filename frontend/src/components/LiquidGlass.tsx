import { motion, type HTMLMotionProps } from "motion/react";
import { forwardRef } from "react";

/**
 * Liquid Glass surface for floating chrome only (header, composer bar, pills,
 * popovers, modals). Never put it behind dense chat or legal text.
 * The recipe lives in `.glass` in styles.css so plain elements can use it too.
 */
export const LiquidGlass = forwardRef<HTMLDivElement, HTMLMotionProps<"div"> & { strong?: boolean }>(
  function LiquidGlass({ className = "", strong = false, ...props }, ref) {
    return <motion.div ref={ref} className={`glass${strong ? " glass-strong" : ""} ${className}`} {...props} />;
  },
);
