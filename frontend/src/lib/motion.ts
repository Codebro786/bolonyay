import type { Transition } from "motion/react";

/** The one spring used for sheets, popovers, message arrivals and morphs (see CLAUDE.md). */
export const SPRING: Transition = { type: "spring", stiffness: 380, damping: 30, mass: 0.8 };

/** Message / card arrival: rises a few pixels and settles with the spring. */
export const ARRIVE = {
  initial: { opacity: 0, y: 14, scale: 0.985 },
  animate: { opacity: 1, y: 0, scale: 1 },
  exit: { opacity: 0, y: -6, scale: 0.985 },
  transition: SPRING,
};
