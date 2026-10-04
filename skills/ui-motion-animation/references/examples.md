# UI Motion — Custom Hooks and Complete Examples

## The useReveal custom hook

```ts
// hooks/use-reveal.ts
import { useRef } from "react";
import { useGSAP } from "@gsap/react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

type RevealOptions = {
  y?: number;
  opacity?: number;
  duration?: number;
  stagger?: number;
  delay?: number;
  start?: string;
};

export function useReveal<T extends HTMLElement>(
  selector: string = ".reveal",
  options: RevealOptions = {}
) {
  const ref = useRef<T>(null);

  useGSAP(() => {
    const els = ref.current?.querySelectorAll(selector);
    if (!els?.length) return;

    gsap.from(els, {
      y: options.y ?? 40,
      opacity: options.opacity ?? 0,
      duration: options.duration ?? 0.8,
      stagger: options.stagger ?? 0.1,
      delay: options.delay ?? 0,
      ease: "power3.out",
      scrollTrigger: {
        trigger: ref.current,
        start: options.start ?? "top 80%",
        toggleActions: "play none none reverse",
      },
    });
  }, { scope: ref, dependencies: [selector, options] });

  return ref;
}

// Usage
function Section() {
  const ref = useReveal<HTMLElement>(".reveal", { stagger: 0.2 });
  return (
    <section ref={ref}>
      <h2 className="reveal">Heading</h2>
      <p className="reveal">Body</p>
    </section>
  );
}
```

`useGSAP` handles cleanup automatically, which is what makes this hook safe under React strict mode's double-mount. A bare `useEffect` would leave a duplicate animation behind.

## Framer Motion: gesture (drag)

```tsx
<motion.div
  drag="x"
  dragConstraints={{ left: -100, right: 100 }}
  dragElastic={0.2}
  onDragEnd={(_, info) => {
    if (info.offset.x > 50) handleSwipeRight();
    if (info.offset.x < -50) handleSwipeLeft();
  }}
  whileDrag={{ scale: 1.05 }}
>
  Swipe
</motion.div>
```

`dragElastic` gives the rubber-band feel past the constraint, and the threshold on `info.offset.x` decides when a drag counts as a swipe.

## Framer Motion: reduced motion

```tsx
import { useReducedMotion } from "framer-motion";

function AnimatedThing() {
  const prefersReduced = useReducedMotion();
  return (
    <motion.div
      initial={{ opacity: 0, y: prefersReduced ? 0 : 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      Content
    </motion.div>
  );
}
```

Note the shape of this: the movement is removed while the fade is kept. Reduced motion means less motion, not no feedback.

## GSAP: reduced motion

```ts
useGSAP(() => {
  const mediaQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  if (mediaQuery.matches) {
    gsap.set(".reveal", { opacity: 1, y: 0 });
    return;
  }
  gsap.from(".reveal", { y: 40, opacity: 0, duration: 0.8, stagger: 0.1, ease: "power3.out",
    scrollTrigger: { trigger: ".section", start: "top 80%" }
  });
}, []);
```

The `gsap.set` in the reduced branch is essential: with `gsap.from`, an element that never animates stays at its start value, which for `opacity: 0` means invisible content.

## View Transitions API

```css
@view-transition { navigation: auto; }

::view-transition-old(hero) { animation: slide-out 300ms ease; }
::view-transition-new(hero) { animation: slide-in 300ms ease; }
```

This is CSS-native, so it needs no JavaScript and no library — but check browser support before relying on it for a critical transition.

## Viewport-aware animation (pause when hidden)

```ts
import { useEffect, useRef } from "react";
import { gsap } from "gsap";

function usePauseOnHidden(animRef: React.RefObject<gsap.core.Tween | null>) {
  const elRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = elRef.current;
    if (!el) return;

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) animRef.current?.play();
        else animRef.current?.pause();
      });
    });

    observer.observe(el);
    return () => observer.disconnect();
  }, [animRef]);

  return elRef;
}
```

An infinite animation running off-screen still consumes CPU and battery. Pausing it is the single cheapest performance win in a motion-heavy page.
