---
name: ui-motion-animation
description: Use when adding motion to an interface - GSAP scroll timelines, Framer Motion enter and exit, layout transitions, CSS micro-interactions, and reduced-motion.
---

# UI Motion and Animation Design

Motion that reads as premium: GSAP, Framer Motion, and CSS used for what each is best at.

## When to use
- Adding scroll-driven reveal animation to a landing page or portfolio
- Writing kinetic typography, parallax, or an infinite marquee
- Adding React state-driven enter and exit animation (modal, dropdown)
- Building a shared layout transition (gallery to lightbox)
- You need drag or gesture animation

## Choosing the tool
- Scroll-driven or complex timelines → GSAP with ScrollTrigger
- React state-driven enter and exit → Framer Motion with AnimatePresence
- Hover and focus micro-interactions → CSS transitions and keyframes
- Shared layout → Framer Motion `layoutId`

## Core principles
- Always handle `prefers-reduced-motion`
- Animate `transform` and `opacity`; `left`, `top`, and `width` trigger reflow
- `useGSAP` handles cleanup automatically — do not reach for `useEffect` with `gsap.context()`

## References
- `references/overview.md` — tool selection, timing guide, easing table, performance checklist
- `references/patterns.md` — GSAP reveal, pin, kinetic type, parallax, marquee; Framer enter and exit, layoutId, gesture, stagger; CSS micro-interactions
- `references/examples.md` — complete code examples and custom hooks
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
