# UI Motion — Tool Selection and Principles

## Which tool for what

```
Live data state        -> Framer Motion (React component lifecycle)
Scroll-driven          -> GSAP with ScrollTrigger (the most capable)
Hover and focus        -> CSS (transition, @keyframes)
Shared layout          -> Framer Motion layoutId
Kinetic typography,
  complex timelines    -> GSAP
Simple enter and exit  -> Framer Motion or CSS
Gestures (drag, swipe) -> Framer Motion
```

Using all three in one project is normal. The choice is about which mechanism drives the animation, not about picking a favourite.

## Recommended stack

| Area | Tool |
|---|---|
| Scroll-based and timelines | `gsap` with `ScrollTrigger` and `useGSAP` |
| React state-driven | `framer-motion` |
| Spring physics | `framer-motion` or `react-spring` |
| View Transitions API | CSS-native page transitions |
| Auto-animate | `@formkit/auto-animate` |
| Text animation | `splittype`, or GSAP's SplitText plugin |
| Lottie | `lottie-react` |
| 3D and shaders | Three.js with `@react-three/fiber` |
| Gestures | Framer Motion's built-in, or `use-gesture` |
| Scroll snap | Native CSS `scroll-snap-type` |

## Easing — choosing correctly

| Ease | Use | GSAP | CSS |
|---|---|---|---|
| Linear | Marquee, loading | `"none"` | `linear` |
| Out | Enter, reveal | `"power3.out"` | `cubic-bezier(0.33, 1, 0.68, 1)` |
| In | Exit, leave | `"power3.in"` | `cubic-bezier(0.32, 0, 0.67, 0)` |
| InOut | Smooth back and forth | `"power3.inOut"` | `cubic-bezier(0.65, 0, 0.35, 1)` |
| Back | Overshoot | `"back.out(1.7)"` | `cubic-bezier(0.34, 1.56, 0.64, 1)` |
| Elastic | Spring feel | `"elastic.out(1, 0.3)"` | a Framer Motion spring |

**Rule:** an entrance uses an out ease, an exit uses an in ease, and a direct user interaction uses in-out.

## Timing — human perception

- **0–100 ms:** reads as instant — micro-interactions
- **100–300 ms:** perceptible but smooth — button press, dropdown
- **300–500 ms:** deliberate — modal, page transition
- **500 ms+:** storytelling — hero reveal, kinetic type

**Rule:** longer distance, longer duration. Roughly 100 px at 200 ms; 1000 px at 600 ms.

## Performance checklist

1. **Animate `transform` and `opacity`** — they are compositor-accelerated. Use `transform: translate/scale` rather than `left`, `top`, `width`, or `height`.
2. **`will-change`** — declare it on the critical path only, and do not sprinkle it: overuse creates layers that consume memory.
3. **Layer promotion** — `transform: translateZ(0)` forces a composited layer when you need one.
4. **`ScrollTrigger.refresh()`** — call it after dynamic content changes the layout.
5. **Profile it** — measure rather than assume; the frames panel is the evidence.
6. **Long loops** — an infinite animation drains battery. Pause it off-screen:

```ts
const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) animationRef.current?.play();
    else animationRef.current?.pause();
  });
});
```

## Accessibility — prefers-reduced-motion

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

This is not optional. Some users experience motion as nausea or migraine, and the preference is a stated requirement, not a hint.

## Common traps

1. **Too much animation** — it becomes noise and loses the focus it was meant to create. The useful question is "what is NOT animated?"
2. **Long scroll pins** — keep a pinned section under about three viewports, or the page feels stuck.
3. **No reverse animation** — an entrance that is smooth while the exit snaps reads as broken. AnimatePresence exists for this.
4. **GSAP with React strict mode** — double-mounting duplicates animations. `useGSAP` handles cleanup; a bare `useEffect` does not.
5. **ScrollTrigger debug markers left in** — `markers: true` must not reach production.
6. **Animating `top`** — it triggers layout reflow. Use `transform: translateY(...)`.
7. **iOS momentum scrolling** — test `-webkit-overflow-scrolling: touch` behaviour on a real device; it is not reproducible in a desktop browser.
