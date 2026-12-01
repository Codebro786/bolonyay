# BoloNyay: instructions for Claude

## Always keep the change log up to date
`docs/CHANGES_SINCE_ENDTERM.md` records every change made after the 7th-semester
end-term evaluation, for the project guide, the evaluators and the YUKTI update.
Whenever you change the code, data, laws, UI, tests or deployment, update that file
in the same commit:
- Add the change under the right section, or add a new numbered section with the date,
  placed just above "Still pending".
- Keep the numbers exact (tests passing, provisions, laws) and explain *why*, not just *what*.
- Update the last section ("Still pending"): remove items that are done and add new ones.

## UI rules (permanent)
These apply to the React site (`frontend/`) and the Streamlit app (`ui/theme.py`).
The `.claude/hooks/no-ai-slop.mjs` hook enforces the banned tokens on every Write/Edit.
Use the `frontend-design` skill in `.claude/skills/` for any UI work.

**Strict negative constraints**
- NEVER use purple, indigo, violet or magenta, in gradients or otherwise: backgrounds,
  buttons, borders, or gradient text (`bg-clip-text`).
- No neon glow shadows, no heavy SaaS card grids, no `ease-in-out` or `linear` CSS
  transitions on interactive UI (use springs; see Motion).

**Colour and surfaces**
- Neutral Apple-inspired monochrome: canvas `#F5F5F7` (light) and pure `#000000` (dark,
  for AMOLED). Text `#1D1D1F` / `#F5F5F7`. One accent: `#007AFF` (dark `#0A84FF`).
- Liquid Glass (`<LiquidGlass />` / `.glass`) ONLY on floating chrome: the top header,
  the prompt composer bar, pills/switchers, popovers and modals. Never behind dense
  chat or legal text, which sits on solid surfaces for legibility.
- Glass recipe: `backdrop-filter: blur(24px) saturate(180%)`; fill `rgba(255,255,255,0.65)`
  light / `rgba(28,28,32,0.65)` dark; rim `1px solid rgba(255,255,255,0.3)` plus
  `inset 0 1px 0 rgba(255,255,255,0.5)`.

**Typography and layout**
- System sans-serif: `-apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text",
  "Noto Sans Devanagari", system-ui, sans-serif` (Devanagari fallback is required for Hindi).
- Display tracking `-0.02em`; generous whitespace; touch targets at least `44px`.

**Motion**
- Use `motion/react` with an underdamped spring for sheets, popovers and message arrivals:
  `{ type: "spring", stiffness: 380, damping: 30, mass: 0.8 }` (exported as `SPRING`
  from `frontend/src/lib/motion.ts`).
- Use `layoutId` shared-element morphing when the floating prompt bar expands or toggles voice mode.
- Respect `prefers-reduced-motion` (`MotionConfig reducedMotion="user"`).
