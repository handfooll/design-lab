# Craft reference

Working vocabulary and rules of thumb: type, colour, layout, 21 named styles, interface patterns, motion, 40 named
effects and 21 UX laws as review questions. Use it to name things precisely in a brief, to name an effect before
looking for a primitive, and as a check on a finished screen. None of it applies to every build: take what the brief
needs.

Every entry is one small block, so `design search <word>` lands on it next to your sites and techniques.

## Type

### Kerning, tracking, leading
Kerning: space between one pair of letters (the font's job, `font-kerning: normal`). Tracking: space across a whole
line (`letter-spacing`): tighten big display type a little (about -0.02em), open up small all-caps labels (0.05 to
0.1em). Leading: line height, about 1.5 for body, 1.05 to 1.2 for big titles.

### x-height
Height of the lowercase letters. Two fonts at the same font-size can look a size apart, so match or pair them by
x-height, not by px. `font-size-adjust` keeps it steady when a fallback font loads.

### Optical centre
Things look centred slightly above the true middle, and lopsided icons (a play triangle) look off when box-centred.
Nudge up a few percent, shift the play icon right a couple of px. Trust the eye over the maths.

### Type scale
One ratio for every size instead of picking px one by one: 1.25 from 16 gives 16, 20, 25, 31, 39. Four or five sizes
per screen read as hierarchy, seven read as noise. Big titles get tighter leading and tracking. Keep the scale in
tokens.css, `clamp()` for fluid sizes.

### Visual hierarchy
The eye goes to the biggest, boldest, highest-contrast thing first. Check: squint at the screen. The first thing you
see should be the thing the page is for.

### Line length (measure)
45 to 75 characters per line for body text. Past about 75 the eye loses its way back to the next line. Build:
`max-width: 65ch` on the text element itself (the paragraph or article), not on the page wrapper.

### Orphan and widow
Orphan (or runt): one short word alone on a paragraph's last line. Widow: a paragraph's last line pushed alone to the
top of the next column. Build: `text-wrap: balance` on headings and captions (only balances short blocks: up to 6 lines
in Chromium, 10 in Firefox), `text-wrap: pretty` on body text (slower, use where it shows), `&nbsp;` as a fallback.

### Tabular numbers
Digits of equal width, so prices in a column, timers and counters don't jiggle. Build:
`font-variant-numeric: tabular-nums` (the font must have them). Keep proportional figures in running text.

## Colour

### OKLCH
A colour space where equal steps in lightness look equal, unlike HSL. Build: `oklch(L C H)`; make a ramp by stepping L
at a fixed hue, and lower C at the very light and very dark ends, which can't hold much chroma.

### Gradients that go grey in the middle
CSS mixes gradients in sRGB by default, so blue to yellow passes through mud. Build:
`linear-gradient(in oklch, #2563eb, #facc15)` keeps the colour (it goes round through teal); add `longer hue` to go
the other way round the wheel; `in oklab` for a straight but clean mix.

### Tinted neutral
Greys with a trace of the brand hue instead of pure grey, so the page feels of one piece. Build:
`oklch(96% 0.01 <brand hue>)` for backgrounds, the same hue at chroma 0.005 to 0.02 for borders and text greys.

### Accent from across the wheel
When the page is mostly one or two colours, take the accent from the opposite side of the colour wheel and use it on
few things. Pairs that work: glacier blue + navy → lemon; deep teal + cream → orange; cream + ink → orchid pink. In
OKLCH: accent hue ≈ main hue + 180, then tune lightness until it pops on the background.

### One loud colour
A neutral page plus one saturated colour used only where you want the eye: the main button, one word, one shape.

### Contrast
Body text 4.5:1 on its background, large text (24px, or 18.66px bold) 3:1, a border that marks a field or control 3:1.
Placeholders and captions are text too: 4.5:1. Test the label on its own fill: bright brand buttons often need dark
text.

### Dark mode without a flash
Set the theme from a small blocking script in `<head>` (saved choice, else `prefers-color-scheme`) before the page
paints. Otherwise a reload flashes the wrong theme first.

## Layout and spacing

### Spacing scale
Every gap from one scale (4, 8, 12, 16, 24, 32, 48, 64), never 13, 15, 19. Few values per screen. Smaller gaps inside a
group, bigger between groups. Padding grows with the type it holds. Check: every gap in devtools is on the scale.

### Nested corners
A rounded box inside a rounded box: inner radius = outer radius − padding, so the curves run parallel. With big padding
the result hits zero; keep a small floor: `max(4px, calc(var(--outer) - var(--pad)))`.

### Button padding
Side padding about twice the top and bottom for text buttons. Same height for text, icon and mixed buttons. Icon-only
buttons are square with equal padding.

### Pill buttons
The round ends eat into the width, so a pill needs more side padding than a rectangle. An icon at the end should sit in
the centre of the end circle: its side padding equals its top padding.

### Icon and text alignment
`align-items: center` centres boxes, not glyphs: an icon next to text can sit visibly high or low. Size the icon to the
text's line height (or cap height) and check it against the letters, not the box.

### Safe area
Notches and home bars cover the edges on phones. Build: `viewport-fit=cover` in the viewport meta, then
`env(safe-area-inset-top)` (and right, bottom, left) as padding on fixed bars and full-bleed layouts.

### Touch target
At least 44×44 pt (Apple) or 48×48 dp (Android) for anything tapped, even a 16px icon. Keep the icon small and grow
the hit area: `.btn { position: relative } .btn::before { content: ""; position: absolute; inset: -10px }`.
Neighbouring hit areas must not overlap.

### Layout shift
Content jumping as images, fonts or late content load. Build: `width` and `height` or `aspect-ratio` on every image
and video, reserved space for anything that arrives later, a metric-matched fallback font. Check: Lighthouse CLS.

### Sticky header and anchor links
Jump links land under a sticky header. Build: `scroll-margin-top: <header height>` on anything with an id, or
`scroll-padding-top` on the scroller.

### Bigger text settings
People raise the system text size; the layout must follow and wrap, not clip. Sizes in rem, no fixed heights on text
boxes, buttons grow with their label. Test at 200% zoom.

## Styles

A style is a bundle of choices that belong together. Pick one per page, then take type, colour, layout and motion from
it. Each recipe: type · colour · layout · motion · where it fits · effects that suit it.

### Swiss (international)
Type: one neutral grotesque, big flush-left titles, strong size contrast. Colour: black, white, one primary. Layout:
strict column grid, lots of white, asymmetry. Motion: almost none, crisp slides. Fits: studios, culture, data. Effects:
text mask, blinds.

### Neo-Swiss poster
The Swiss base (big sans title, strict grid, black-and-white photo, one loud colour) plus a neo layer: grainy gradient,
a foreign script used as a graphic shape, the title pushed to a huge size. Fits: events, music, fashion. Effects:
kinetic typography, variable font animation.

### Editorial (magazine)
Type: a serif display with a quiet sans for UI, italics for emphasis, drop caps or big numerals. Colour: paper white or
cream, ink black, one muted accent. Layout: columns of varied width, pull quotes, captions under photos. Motion: slow
fades, image reveals. Fits: restaurants, hotels, long reads. Effects: mask transition, line draw.

### Quiet minimal
Type: one family, small sizes, generous tracking on labels. Colour: tinted neutrals, low contrast surfaces, one soft
accent. Layout: lots of space, few elements, centred or thin grid. Motion: slow ease-out fades, nothing bounces. Fits:
cafes, wellness, craft goods, architecture. Effects: blur fade, light sweep (rare).

### Brutalist
Type: system or mono fonts, raw sizes, underlined links. Colour: browser defaults or harsh pairs (black on yellow).
Layout: visible borders, stacked blocks, no rounding, no shadows. Motion: instant or none, hard cuts. Fits: artists,
zines, dev tools. Effects: glitch, stop-motion, text scramble.

### Neo-brutalism
Friendly brutalism: thick black outlines, hard offset shadows (4 to 8px, no blur), flat bright fills (yellow, pink,
mint), chunky rounded sans. Buttons press down into their shadow on click. Fits: startups, education, playful SaaS.
Effects: pop-in, wiggle, overshoot.

### Bento grid
Type: one clean sans, a big number or headline per tile. Colour: neutral cards on a slightly darker background, one
accent tile. Layout: a grid of rounded tiles of different sizes, each showing one feature. Motion: tiles fade up with a
stagger, small hover lifts. Fits: product features, portfolios. Effects: count-up, spotlight card, light sweep.

### Glassmorphism
Frosted panels over a colourful background: `backdrop-filter: blur()`, a thin light border, a faint inner highlight.
Needs a busy or gradient backdrop to show. Check text contrast on every panel. Fits: dashboards, app promos, music.
Effects: aurora background, light sweep.

### Neumorphism (soft UI)
Elements pressed out of or into the same-coloured surface with paired light and dark shadows. Very low contrast, so
weak for accessibility: use only for a few controls, never for text inputs or key buttons. Fits: gadgets, settings
concepts.

### Claymorphism
Soft, puffy 3D-looking cards and icons: big radii, pastel fills, inner shadows for depth, outer soft shadow. Fits: kids,
education, friendly apps. Effects: pop-in, overshoot, wiggle.

### Dark luxury
Type: a high-contrast serif or thin wide sans, wide tracking in caps. Colour: near-black tinted toward warm or green,
gold or champagne accent used sparingly. Layout: big photography, slow pacing, few words. Motion: slow fades and
image zooms (1 s and up). Fits: hotels, fine dining, jewellery, perfume. Effects: light sweep, mask transition, zoom
through.

### Organic and earthy
Type: a soft serif or rounded sans. Colour: clay, sand, olive, oat, tinted neutrals. Layout: rounded or blob shapes,
hand-drawn lines, textured photos. Motion: gentle, slightly slow, drifting. Fits: cafes, bakeries, farms, wellness.
Effects: line draw, liquid motion, wave text.

### Retro print (grain and risograph)
Type: chunky display serifs or condensed grotesques. Colour: 2 to 3 spot colours that overprint, off-white paper.
Layout: halftone photos, misregistered layers, grain over everything (SVG `feTurbulence` noise). Motion: stop-motion
jumps, line boil. Fits: food, music, indie brands. Effects: stop-motion, line boil, pixelate.

### Y2K and retro-futurism
Type: wide or extended sans, pixel or techno display fonts. Colour: chrome gradients, iridescent blues and pinks,
black. Layout: floating 3D objects, stars and sparkles, rounded frames. Motion: spinning, shine, loops. Fits: fashion,
music, youth brands. Effects: light sweep, ping-pong loop, kaleidoscope.

### Bauhaus and geometric
Type: geometric sans, all caps for labels. Colour: red, yellow, blue, black on off-white. Layout: circles, squares and
triangles as structure, strong diagonals, flat colour fields. Motion: shapes slide and rotate into place. Fits:
culture, architecture, education. Effects: shape morph, shape transition, repeater.

### Memphis and playful
Clashing pastels and brights, squiggles, dots and zigzags scattered as decoration, geometric shapes with patterns,
bold rounded type. Motion: bouncy, wiggly. Fits: kids, events, food delivery, playful brands. Effects: wiggle, burst,
pop-in.

### Maximalist collage
Cut-out photos, stickers, tape, mixed fonts, layers overlapping on purpose. Still needs one clear reading order and one
main action. Fits: fashion, music, festivals. Effects: parallax, flip, kinetic typography.

### Type-led (kinetic)
The type is the picture: huge headlines that fill the screen, few or no images, words that move on scroll. Colour:
mono plus one accent. Fits: agencies, portfolios, launches. Effects: kinetic typography, text mask, variable font
animation, zoom through.

### Terminal and dev-tool
Type: monospace for labels and code, a clean sans for reading. Colour: dark background, one neon accent (green, amber
or violet), muted greys. Layout: dense, boxed, keyboard hints visible. Motion: typing, blinking cursor, fast and
precise. Fits: developer products, AI tools. Effects: typewriter, text scramble, glitch (rare).

### Gradient mesh and aurora
Soft blurred colour blobs drifting behind content, often on dark. Type: clean sans, high contrast over the glow.
Motion: very slow drifting background, everything else calm. Fits: SaaS, AI, fintech landing pages. Effects: aurora
background, particles (light), light sweep.

### Scandinavian soft
Type: rounded or humanist sans, sentence case. Colour: warm whites, birch, pale blue or sage, one deeper tone. Layout:
roomy, card-based, friendly illustrations. Motion: soft and quick, gentle ease-out. Fits: home goods, family services,
banks that want to feel human. Effects: blur fade, count-up.

## Interface patterns

### Affordance
How a thing shows what it does: buttons look pressable, links look like links, draggable things have a handle. Check:
could a first-time visitor tell what is clickable without hovering?

### Combobox
A text input with a list of suggestions. Hard to get right for keyboard and screen readers. Use a native `<select>` or
`<datalist>` when they fit, otherwise follow the ARIA combobox pattern or a tested headless library.

### Empty state
What a list, inbox or dashboard shows before there is data. Say what will appear here and offer the one action that
fills it. Never a blank area.

### Skeleton screen
Grey shapes in the layout of the coming content while it loads. Feels faster than a spinner and reserves the space.
Use for waits over about 300 ms and match the real layout.

### Optimistic update
Show the result of an action at once (like, rename, move) and sync in the background. If the server fails, roll back
and say so.

### Submit buttons
Disable the button and change its label ("Saving…") while the request runs, so a double click can't send twice. Put
inputs in a `<form>` with a submit handler so Enter works.

### Form validation
Check a field on blur or on submit, not on every keystroke. Once a field has shown an error, re-check as they type so
the error clears the moment it's fixed.

### Error states
When a request fails, say what happened and offer a retry. Never a spinner that runs forever or a blank screen.

### Toasts
Pause the timer on hover and while the tab is hidden. Anything destructive gets Undo in the toast.

### Undo instead of vanishing
Swipe to delete or archive should show where the item went and offer Undo, not just make it disappear. For small
actions Undo beats an "Are you sure?" dialog.

### Destructive actions hidden behind hover
A close or delete button that appears only on hover pops up under the pointer and gets clicked by mistake. Show it
always (give the label a `min-width` so nothing shifts). Hover-reveal is fine for a button that only opens a menu.

### Hover menus and submenus
Moving diagonally from an item to its submenu crosses other items and closes it. A close delay makes every menu feel
slow; a fixed "safe triangle" leaves the item under a resting pointer dead. Better: keep the last few pointer
positions and hold the submenu open only while the pointer is really heading toward it, re-checking every ~50 ms.

### Scrollable tabs
Tabs wider than their bar: fade the overflowing edge with `mask-image`, show the fade only when there is more to scroll
(scroll-driven animation), arrow buttons for mouse users only, and `scroll-padding` so a focused tab never sits under
the fade.

### Times and time zones
Show a meeting time with its time zone and the viewer's local time, and keep both in the confirmation.

### Address autocomplete
Picking a suggestion must not wipe what the person already typed (flat number, building). Preview the change and show
the full address to confirm.

### Long pages
Give a sense of place: a thin progress line that grows with the scroll and a label naming the current section. Build:
a `scaleX` bar on `animation-timeline: scroll()`.

### Members and seats settings
Pending invites in their own section with Resend, seats used next to the Invite button, one line explaining each role,
"last active" as relative time, Remove in the row menu, invites that expire, and the last owner can never be demoted.

### Link previews
An Open Graph image (1200×630) plus title and description, so a shared link shows a card.

### Honest persuasion
Social proof, scarcity, anchoring, framing, reciprocity, a head start on progress: they work and are easy to abuse. Use
them only when true: real numbers, real reviews, real deadlines. No fake countdowns, fake discounts or guilt copy.

## Motion

### Decoration test
Take the animation away. If nothing gets harder to understand, it was decoration. Keep motion that shows where
something came from, that it grew, or in what order things happen; cut the rest. Things people use all day, and
anything moved by the arrow keys, should not animate.

### Ease-out
Things entering or leaving: ease-out (moves at once, answers the input), never ease-in. Things moving on screen:
ease-in-out. Linear only for constant motion (spinners, marquees, progress). Custom curves beat the built-in keywords,
e.g. `cubic-bezier(0.23, 1, 0.32, 1)` out, `cubic-bezier(0.645, 0.045, 0.355, 1)` in-out.

### Duration
Interface motion 100 to 300 ms: small things faster, big things slower. A 180 ms dropdown feels faster than a 400 ms
one. Page-level transitions can go to about 500 ms.

### Transform and opacity
Move with `transform`, fade with `opacity`: they skip layout and paint. `will-change: transform` only on an element
that visibly shakes or stutters while animating, not everywhere.

### Press feedback
Buttons scale to about 0.97 on `:active`, fast (about 100 ms).

### Entrances
Start from `scale(0.95)` and `opacity: 0`, never from `scale(0)`. A crossfade that still feels harsh gets 2px of
`filter: blur()` on the way.

### Origin-aware popovers
Menus, popovers and dropdowns grow from the button that opened them: set `transform-origin` to the trigger's side
(headless libraries such as Radix and Base UI expose a CSS variable for it).

### Tooltips in a row
Delay the first tooltip. Once one is open, show the next instantly and without animation as the pointer moves along.

### Hover on touch screens
Wrap hover effects in `@media (hover: hover) and (pointer: fine)` so taps don't leave sticky hover states. To avoid
flicker, move a child on hover, not the hovered element itself.

### Stagger
Animate a group one item after another with a small step (40 to 80 ms) and cap the total (about 400 ms for the whole
group) so the last item isn't late.

### Interruptible
Motion that answers input must change direction mid-way without a jump: CSS transitions or springs that retarget from
the current value, not one-shot keyframes that must finish first.

### Swapping one element for another
When an icon or label is replaced, the new one takes its place at once while the old one leaves (in Motion:
`AnimatePresence mode="popLayout"`).

### Arcs
Things that travel across the screen move on a curve, not a straight line. At the top of the arc they scale up a little
and the shadow grows, as if lifted. Build: `offset-path`, or different easings on x and y.

### Rolling numbers
Changing numbers roll their digits like an odometer instead of swapping, with tabular numbers so the width holds.

### Pinch and drag
Content stays under the fingers: zoom around the pinch point, then settle softly with a spring at the limits.

### Loading as progress
A loader that fills toward an end (steps, a bar) makes waiting feel shorter than an endless spinner.

### Reduced motion
`@media (prefers-reduced-motion: reduce)`: keep fades and colour changes, drop travel, parallax, zoom and autoplay.

### View transitions (shared element)
Same page: wrap the DOM change in `document.startViewTransition(() => update())`. Give an element the same
`view-transition-name` before and after, and the browser morphs its position and size; style the parts with
`::view-transition-old(name)` and `::view-transition-new(name)`. Between pages (same origin only): add
`@view-transition { navigation: auto; }` to both pages. Not in every browser yet, so the page must work without it;
turn it off under reduced motion.

## Effects vocabulary

Name the effect, then search for it. "Heavy" means canvas or WebGL: check phones, battery and reduced motion.

### Shatter
The picture breaks into shards that fly apart. Build: WebGL or canvas triangles; a few `clip-path` pieces for a light
version. Heavy.

### Exploded view
An object's parts separate along their axes to show how it's put together. Build: stacked layers moved with transforms
on a scroll-driven timeline.

### Text scramble
Letters cycle through random characters before settling on the real text. Build: JS swapping characters per frame, a
monospace or tabular font to stop jitter, the final text in `aria-label`.

### Pixelate
The image breaks into big blocks and back. Build: draw to a small canvas and scale it up with
`image-rendering: pixelated`, or a shader.

### Page curl
A corner lifts and the page turns like paper. Build: WebGL or a page-flip library; a plain 3D `rotateY` for a flat flip.
Heavy.

### Wave text
Letters rise and fall one after another. Build: split into spans, one keyframe, `animation-delay: calc(var(--i) * 50ms)`.

### Cube transition
Two scenes are faces of a turning cube. Build: `perspective` on the parent, `transform-style: preserve-3d`, faces
rotated 90deg.

### Kaleidoscope
An image mirrored into a symmetric repeating pattern. Build: shader or canvas with rotated mirrored slices. Heavy.

### Text mask
An image or video shows through the letters. Build: `background-clip: text` with `color: transparent`, or `mask-image`
or an SVG mask for video.

### Push transition
The new scene slides in and pushes the old one out the same way. Build: both translated together by 100%, or a view
transition with matching keyframes.

### Variable font animation
Weight, width or slant change smoothly. Build: a variable font and animated `font-variation-settings` (or
`font-weight`). Width changes reflow the text: give it room.

### Motion path
An object follows a drawn curve. Build: `offset-path: path("M…")` and animate `offset-distance` from 0% to 100%.

### Blinds
The scene is cut into strips that open or close like window blinds. Build: N strips with staggered `clip-path: inset()`
or `scaleY`.

### Repeater
One shape copied many times with a growing offset, rotation or scale. Build: a loop of elements with `--i` in `calc()`
transforms, or SVG `<use>`.

### Text on path
Text runs along a curve or a circle. Build: SVG `<textPath href="#curve">`; animate `startOffset` to make it run.

### Stop-motion
Movement in visible jumps at a low frame rate. Build: `steps(n)` timing or a sprite sheet, about 8 to 12 frames per
second.

### Wiggle
A small, restless jitter. Build: short keyframes with a few small rotate and translate values, or JS noise.

### Ping-pong loop
Plays forward, then backward, forever. Build: `animation-direction: alternate` with
`animation-iteration-count: infinite`.

### Line boil
Hand-drawn lines that shimmer from frame to frame. Build: SVG `feTurbulence` + `feDisplacementMap`, switching between
2 or 3 seeds with `steps()` timing.

### Split screen
The frame divides into panels showing different things at once. Build: CSS grid with animated tracks or `clip-path`
reveals.

### Zoom through
The camera dives into something (a letter, a window) and comes out in the next scene. Build: scale a layer hugely
around its `transform-origin` on scroll, swap the scene once it fills the screen.

### Pop-in
Bounces into view instead of just appearing. Build: scale 0.9 → 1 on an overshoot curve,
`cubic-bezier(0.34, 1.56, 0.64, 1)`, or a spring.

### Liquid transition
Liquid floods the screen and becomes the next scene. Build: an SVG path morph or blob mask, or a shader. Heavy.

### Count-up
A number runs up fast and slows into its final value. Build: `requestAnimationFrame` with ease-out, tabular numbers,
the final value already in the HTML for screen readers and no-JS.

### Particles
Tiny pieces fly out and scatter. Build: a canvas particle loop with a capped count on phones. Heavy.

### Mask transition
The next scene opens inside a growing shape. Build: animate `clip-path: circle()` from the click point, or a mask size.

### Kinetic typography
The words themselves move, scale and rearrange in rhythm. Build: split text into lines or words and run a timeline
(WAAPI or GSAP).

### Shape morph
One shape melts into another. Build: interpolate an SVG path `d` (same number of points), or `clip-path: path()`.

### Parallax
Near layers move faster than far ones. Build: `animation-timeline: view()` with different translate amounts per layer.
Keep it subtle; flatten it under reduced motion.

### Glitch
The picture briefly breaks into offset slices and split colour channels. Build: copied layers with `clip-path` slices
and `translateX` jitter on `steps()`. Keep it short and never flash more than 3 times a second.

### Burst
Lines and dots shoot outward as something appears (a like button). Build: small spans moved out from the centre, fast
ease-out, fading as they go.

### Shape transition
Big shapes sweep across and uncover the next scene. Build: full-screen shapes translated across, the content swapped
while covered.

### Typewriter
Text appears one letter at a time. Build: `steps(n)` on a width in `ch` for monospace, or JS; the full text stays
readable to screen readers.

### Motion trail
Fading copies are left behind a moving object. Build: a few clones with delayed animations and lower opacity, or a
canvas cleared with a semi-transparent fill.

### Flip
Turns over like a card. Build: `rotateY(180deg)`, `backface-visibility: hidden`, `perspective` on the parent. Not to be
confused with the FLIP layout technique (First, Last, Invert, Play: animate from the old box to the new one).

### Liquid motion (gooey)
Shapes stretch and merge like drops. Build: an SVG filter of blur plus a high-contrast `feColorMatrix`.

### Line draw
A line draws itself on. Build: SVG with `pathLength="1"`, `stroke-dasharray: 1`, animate `stroke-dashoffset` 1 → 0.

### Overshoot
Goes a little past the target, then settles back. Build: `cubic-bezier(0.34, 1.56, 0.64, 1)` or a spring. Small amounts
for interface parts.

### Light sweep (shine)
A band of light slides across a surface. Build: a skewed gradient pseudo-element translated across with
`overflow: hidden`, or an animated `background-position`.

### Impact shake
The frame shakes on a hit or an error. Build: short `translateX` keyframes of ±4 to 8px that decay, about 300 ms; one
small shake for a form error; off under reduced motion.

## UX laws as review questions

Ask these of a finished screen. A "no" is worth a look, not an automatic change.

### Aesthetic-usability effect
People forgive small problems in things that look good. Is the polish hiding a problem a real user would hit?

### Law of proximity
Things near each other read as a group. Are labels closer to their own field than to the next one, and related items
closer than unrelated ones?

### Von Restorff effect (isolation)
The one thing that looks different is the one remembered. Is exactly one thing different here, and is it the main
action?

### Zeigarnik effect
Unfinished things stay on the mind. Do progress, checklists or a partly revealed picture invite people to finish?

### Tesler's law (conservation of complexity)
Some complexity can't be removed, only moved. Is the system carrying it (defaults, formatting, smart input) instead of
the user?

### Law of Prägnanz (simplicity)
People read shapes in their simplest form. Can the layout, icon or chart be read at a glance?

### Serial position effect
First and last items are remembered best. Are the key items at the start and the end of the nav and lists?

### Progressive disclosure
Does the screen show what most people need now, with the rest one step away?

### Law of common region
Things inside one border or background read as a group. Do cards and panels group what belongs together, and only that?

### Goal-gradient effect
Effort grows as the goal gets close. Does the flow show how near the end is, maybe with a head start?

### Law of similarity
Things that look alike seem to work alike. Do same-looking things behave the same, and different things look
different?

### Recognition over recall
Can people pick from what's visible (recent items, suggestions, examples) instead of remembering it?

### Pareto principle
About 80% of use comes from about 20% of features. Are the few most-used actions the easiest to reach?

### Occam's razor
Can anything be removed without losing what it does?

### Parkinson's law
A task fills the time it's given. Does it take less time than people expect (autofill, defaults, fewer fields)?

### Law of uniform connectedness
Visually connected things (a line, a shared background) read as related, even more than nearness. Do connectors join
only what belongs together?

### Paradox of the active user
People skip instructions and start using. Does the interface teach in place (hints, empty states) rather than in a tour
or a manual?

### Cognitive load
How much must someone hold in mind here? Fewer choices, smaller steps, shorter labels.

### Hick's law
More choices mean slower decisions. How many options compete for the main decision, and can it be fewer (one button
and a few links instead of several buttons)?

### Default effect
People keep the preselected option. Is the default the one most people should keep, and is it fair to them?

### Peak-end rule
People judge an experience by its best moment and its end. Where is the high point, and does the flow end well (a
clear success state, not a blank page)?
