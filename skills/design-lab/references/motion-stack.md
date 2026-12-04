# Motion stack: GSAP, Lenis, Vanta

Contents: When to use which, Load, Tokens into GSAP, Smooth scroll with Lenis, Reduced motion, Pinned scroll scene,
Split text reveal, Batch reveals, Horizontal scroll section, Flip layout change, SVG draw and morph, Vanta
backgrounds, Vanta in production, Clean up, Licences.

The three libraries most scroll-driven sites are built on. CSS stays the default: reach for this stack only when the
section plan needs scroll scenes, pinned sections, split text or a live 3D background. Versions are pinned and were
checked on 2026-12-04; load them from jsDelivr with exact versions, never `@latest`.

## When to use which

### Pick the tool
CSS transitions and scroll-driven animations for hovers, entrances and simple progress. GSAP for timelines, scrubbed
or pinned scroll scenes, split text, layout changes (Flip), SVG drawing and morphing. Lenis for weighted, smooth
wheel scrolling on marketing pages with scroll scenes. Vanta for a live 3D background behind a hero. Never Lenis in app
screens, long forms or pages full of nested scroll areas: native scroll is faster and more accessible there.

## Load

### Script tags
```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/lenis@1.3.30/dist/lenis.css">
<script src="https://cdn.jsdelivr.net/npm/lenis@1.3.30/dist/lenis.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/gsap.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/ScrollTrigger.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/CustomEase.min.js" defer></script>
<!-- only what the page uses: SplitText, Flip, DrawSVGPlugin, MorphSVGPlugin (same folder) -->
<script src="main.js" defer></script>
```
Then `gsap.registerPlugin(ScrollTrigger, CustomEase)` (plus any other plugin) at the top of main.js.

## Tokens into GSAP

### Easing and durations from tokens.css
GSAP can't read `cubic-bezier()` strings, so turn the CSS tokens into named eases once, then every tween uses them:
```js
const css = getComputedStyle(document.documentElement), v = n => css.getPropertyValue(n).trim();
const bez = n => v(n).replace(/cubic-bezier\(|\)|\s/g, '');          // ".22,1,.36,1"
CustomEase.create('out', bez('--ease-out')); CustomEase.create('inOut', bez('--ease-in-out'));
const sec = n => parseFloat(v(n)) / 1000;                              // "320ms" -> .32
gsap.defaults({ ease: 'out', duration: sec('--dur-base') });
```
Scrubbed tweens use `ease: 'none'`: the scroll is the easing.

## Smooth scroll with Lenis

### Lenis wired to ScrollTrigger
One clock for both, so pinned scenes never lag behind the scroll:
```js
const lenis = new Lenis({ lerp: 0.1, anchors: true });   // lerp .08 to .12; lower feels heavier
lenis.on('scroll', ScrollTrigger.update);
gsap.ticker.add(t => lenis.raf(t * 1000));
gsap.ticker.lagSmoothing(0);
```
Mark areas that must scroll natively (modals, menus, code blocks) with `data-lenis-prevent`. Stop it while a modal is
open (`lenis.stop()` / `lenis.start()`). Touch devices keep native scrolling by default; leave it that way.

## Reduced motion

### One switch for everything
Build every scroll scene inside `gsap.matchMedia()`, so reduced motion gets the final state and GSAP undoes the rest:
```js
const mm = gsap.matchMedia();
mm.add('(prefers-reduced-motion: no-preference)', () => { /* Lenis, scenes, Vanta */ });
mm.add('(prefers-reduced-motion: reduce)', () => { gsap.set('[data-reveal]', { opacity: 1, y: 0 }); });
```
Create Lenis inside the first branch too, and destroy it in its returned cleanup function.

## Recipes

### Pinned scroll scene
A section holds still while its content animates over a set scroll distance:
```js
gsap.timeline({ scrollTrigger: { trigger: '.scene', start: 'top top', end: '+=150%', pin: true, scrub: 0.6 } })
  .from('.scene .media', { scale: 0.6, ease: 'none' })
  .from('.scene .caption', { opacity: 0, y: 40, ease: 'none' }, '<50%');
```
`end` in % of the viewport: 100 to 200% per scene. `scrub: 0.6` smooths, `true` sticks to the wheel. Pin a wrapper,
never an element that is itself transformed.

### Split text reveal
Headlines come in by line, each line sliding up out of a mask:
```js
SplitText.create('.hero h1', { type: 'lines', mask: 'lines', autoSplit: true,
  onSplit: s => gsap.from(s.lines, { yPercent: 100, stagger: 0.08, duration: sec('--dur-slow') }) });
```
`autoSplit` re-splits on resize and font load. Screen readers still get the whole sentence. Lines for headlines, words
for short slogans, characters only for a few letters.

### Batch reveals
Many cards fading in as they arrive, in small groups instead of one trigger each:
```js
ScrollTrigger.batch('[data-reveal]', { start: 'top 85%', once: true,
  onEnter: els => gsap.from(els, { opacity: 0, y: 24, stagger: 0.06 }) });
```
Use sparingly: "everything fades up" is a slop tell. Reveal what benefits from arriving in order.

### Horizontal scroll section
Vertical scroll moves a row of panels sideways while the section is pinned:
```js
const row = document.querySelector('.h-row');
gsap.to(row, { x: () => -(row.scrollWidth - innerWidth), ease: 'none',
  scrollTrigger: { trigger: '.h-wrap', pin: true, scrub: 1, invalidateOnRefresh: true,
                   end: () => '+=' + row.scrollWidth } });
```
Give every panel a heading so keyboard and touch users can follow; on phones consider plain vertical stacking.

### Flip layout change
Animate between two layouts (filter, grid to list, expand a card) by recording, changing the DOM, then playing:
```js
const state = Flip.getState('.card');
grid.classList.toggle('list');                       // any DOM or class change
Flip.from(state, { duration: sec('--dur-base'), ease: 'inOut', absolute: true, nested: true });
```
The GSAP answer to view transitions; works in every browser.

### SVG draw and morph
Line draw: `gsap.from('path', { drawSVG: 0, duration: 1.2 })` (DrawSVGPlugin). Shape morph:
`gsap.to('#a', { morphSVG: '#b' })` (MorphSVGPlugin), point counts may differ. Both scrub well on scroll.

### Vanta backgrounds
A live three.js background (waves, fog, net, birds, clouds, halo, topology, globe, cells, rings, dots, trunk, ripple)
behind a hero. Loads three.js r134 exactly, which Vanta needs as `window.THREE`:
```html
<script src="https://cdn.jsdelivr.net/npm/three@0.134.0/build/three.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/vanta@0.5.24/dist/vanta.fog.min.js" defer></script>
```
```js
const fx = VANTA.FOG({ el: '.hero', mouseControls: true, touchControls: false, gyroControls: false,
  highlightColor: 0xffc300, baseColor: 0x0b1026, blurFactor: 0.6, speed: 0.8 });
```

### Vanta in production
Colours as hex numbers from the tokens. About 120 KB gzipped with three.js. One per page, a still image under
reduced motion and on low-power phones, `fx.destroy()` when the section leaves for good. Vanta is no longer updated
(last release 2024): fine for a background, don't build on its internals.

### Clean up
Single-page apps and pages that swap content: `ScrollTrigger.getAll().forEach(t => t.kill())` or `mm.revert()`,
`lenis.destroy()`, `fx.destroy()`. After images or fonts change the layout: `ScrollTrigger.refresh()`.

## Licences

### What each allows
GSAP 3.15: Webflow's standard no-charge licence. Free for any site, commercial included, with every plugin (SplitText,
MorphSVG, DrawSVG, ScrollSmoother, Flip, CustomEase). Not allowed: building a no-code visual animation tool that
competes with Webflow's. Lenis 1.3: MIT. Vanta 0.5: MIT, needs three.js (MIT) or p5.js (LGPL) for some effects.
