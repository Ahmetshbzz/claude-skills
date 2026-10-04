# UI Motion — GSAP and Framer Motion Patterns

## GSAP setup

```bash
bun add gsap
```

```tsx
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useGSAP } from "@gsap/react";

gsap.registerPlugin(ScrollTrigger, useGSAP);
```

## GSAP: reveal on scroll

```tsx
function HeroSection() {
  const container = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    gsap.from(".reveal", {
      y: 60,
      opacity: 0,
      duration: 1,
      stagger: 0.15,
      ease: "power3.out",
      scrollTrigger: {
        trigger: container.current,
        start: "top 80%",
        toggleActions: "play none none reverse",
      },
    });
  }, { scope: container });

  return (
    <section ref={container}>
      <h1 className="reveal">Heading</h1>
      <p className="reveal">Description</p>
      <button className="reveal">Get started</button>
    </section>
  );
}
```

`scope` confines the selector to the container, so the animation does not reach elements elsewhere on the page. `toggleActions: "play none none reverse"` is what makes the reveal reverse when the user scrolls back up.

## GSAP: pinned progress

```tsx
useGSAP(() => {
  const tl = gsap.timeline({
    scrollTrigger: {
      trigger: container.current,
      start: "top top",
      end: "+=3000",
      pin: true,
      scrub: 1,
      anticipatePin: 1,
    },
  });

  tl.to(".step-1", { opacity: 0, y: -50 })
    .from(".step-2", { opacity: 0, y: 50 }, "<")
    .to(".step-2", { opacity: 0, y: -50 }, "+=1")
    .from(".step-3", { opacity: 0, y: 50 }, "<");
}, { scope: container });
```

Keep the pinned distance under roughly three viewports, or the page feels stuck to the user. `anticipatePin: 1` reduces the jump that a pin can cause on load.

## GSAP: kinetic typography

```tsx
function KineticTitle({ text }: { text: string }) {
  const ref = useRef<HTMLHeadingElement>(null);

  useGSAP(() => {
    const chars = ref.current?.querySelectorAll("span");
    if (!chars) return;

    gsap.from(chars, {
      y: 100,
      opacity: 0,
      rotationX: -90,
      duration: 0.8,
      stagger: 0.03,
      ease: "back.out(1.2)",
      scrollTrigger: { trigger: ref.current, start: "top 75%" },
    });
  }, { scope: ref });

  return (
    <h1 ref={ref}>
      {text.split("").map((char, i) => (
        <span key={i} className="inline-block">{char === " " ? " " : char}</span>
      ))}
    </h1>
  );
}
```

Splitting into `inline-block` spans is required for `transform` to apply per character; a plain inline element ignores it. Keep a non-breaking space for spaces so they do not collapse.

## GSAP: parallax layers

```tsx
useGSAP(() => {
  gsap.utils.toArray<HTMLElement>(".parallax").forEach((el) => {
    const speed = parseFloat(el.dataset.speed || "0.5");
    gsap.to(el, {
      y: () => -(window.innerHeight * speed),
      ease: "none",
      scrollTrigger: { trigger: el, start: "top bottom", end: "bottom top", scrub: true },
    });
  });
}, []);
```

`ease: "none"` is deliberate: a parallax layer must track the scroll linearly, or it visibly lags the page.

## GSAP: marquee

```tsx
function Marquee({ items }: { items: string[] }) {
  const ref = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    const track = ref.current?.querySelector(".track");
    if (!track) return;
    const width = track.scrollWidth / 2;

    gsap.to(track, { x: -width, duration: 20, ease: "none", repeat: -1 });
  }, []);

  return (
    <div ref={ref} className="overflow-hidden">
      <div className="track flex gap-8 whitespace-nowrap">
        {[...items, ...items].map((item, i) => (
          <span key={i} className="text-2xl font-bold">{item}</span>
        ))}
      </div>
    </div>
  );
}
```

The list is duplicated and the animation travels exactly half the track width — that is what makes the loop seamless.

## Framer Motion: enter and exit

```tsx
import { AnimatePresence, motion } from "framer-motion";

function Modal({ isOpen, onClose }: Props) {
  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
        >
          <motion.div
            className="bg-background rounded-lg p-6"
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.9, opacity: 0 }}
            transition={{ type: "spring", stiffness: 300, damping: 30 }}
            onClick={(e) => e.stopPropagation()}
          >
            Content
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
```

`AnimatePresence` is what keeps the component mounted through its exit animation. Without it the exit snaps — the most common reason a modal "feels wrong".

## Framer Motion: shared layout

```tsx
function Gallery({ photos }: Props) {
  const [selected, setSelected] = useState<Photo | null>(null);

  return (
    <>
      <div className="grid grid-cols-3 gap-4">
        {photos.map((p) => (
          <motion.img
            key={p.id}
            layoutId={`photo-${p.id}`}
            src={p.thumb}
            className="cursor-pointer rounded"
            onClick={() => setSelected(p)}
          />
        ))}
      </div>
      <AnimatePresence>
        {selected && (
          <motion.div className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center"
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onClick={() => setSelected(null)}
          >
            <motion.img layoutId={`photo-${selected.id}`} src={selected.full}
              className="max-h-[90vh] max-w-[90vw] rounded" />
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
```

The shared `layoutId` is what produces the thumbnail-to-fullsize transition; the two elements must carry the same id.

## Framer Motion: stagger children

```tsx
const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.1 } },
};
const item = {
  hidden: { y: 20, opacity: 0 },
  show: { y: 0, opacity: 1 },
};

<motion.ul variants={container} initial="hidden" animate="show">
  {items.map((i) => (
    <motion.li key={i.id} variants={item}>{i.name}</motion.li>
  ))}
</motion.ul>
```

The parent drives the timing and the children only declare their own states — changing the stagger means editing one value.

## CSS micro-interactions

```css
/* Button press */
.button { transition: transform 150ms cubic-bezier(0.34, 1.56, 0.64, 1); }
.button:active { transform: scale(0.96); }

/* Smooth underline */
.link {
  background-image: linear-gradient(currentColor, currentColor);
  background-size: 0% 1px;
  background-position: 0 100%;
  background-repeat: no-repeat;
  transition: background-size 300ms ease;
}
.link:hover { background-size: 100% 1px; }

/* Skeleton shimmer */
@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}
.skeleton {
  background: linear-gradient(90deg, rgb(var(--muted)) 25%, rgb(var(--muted-foreground) / 0.2) 50%, rgb(var(--muted)) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s ease-in-out infinite;
}
```

An underline animated through `background-size` costs nothing on the layout, unlike animating a border or a pseudo-element's width.
