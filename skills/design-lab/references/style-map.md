# Style map: from a brief to a style to a kit

Contents: Recognise the style (five signals, sector picks, tone words, tie-breaks, two styles at once), Motion tiers,
Where to look, Style kits (one per style in craft.md).

Step 3 of a whole-site build: read the brief, name one style, take its kit (signature effect and ready-made pick,
support, motion tier, type, colour, references, what to avoid). Recipes: craft.md "Styles"; builds: motion-stack.md.

## Recognise the style

### Five signals
Read the brief for: 1) sector, 2) audience and price level, 3) the tone words the user used, 4) what carries the page
(photos, numbers, text, product screens), 5) the client's own material (logo, signs, packaging, colours). Pick the
style that fits at least three. When sector and tone are clear, ask nothing; otherwise one question: "Closer to A or
B?" with the two best candidates. Say the pick and why in one line before the direction.

### Sector picks
Restaurant, cafe, bakery: Editorial, Organic, Retro print. Hotel, fine dining, jewellery, perfume: Dark luxury,
Editorial. Wellness, craft goods, architecture: Quiet minimal, Scandinavian soft. Developer tools, AI products:
Terminal, Swiss, Bento. SaaS and fintech: Bento, Swiss, Gradient mesh. Education, kids: Claymorphism, Neo-brutalism,
Memphis. Agencies, portfolios: Type-led, Swiss, Brutalist. Fashion, music, festivals: Neo-Swiss poster, Maximalist,
Y2K. Culture, museums: Swiss, Bauhaus, Editorial. Banks, family services: Scandinavian soft, Swiss.

### Tone words
"premium, exclusive, refined": Dark luxury, Editorial. "calm, natural, honest": Quiet minimal, Organic. "bold, fun,
loud": Neo-brutalism, Memphis. "precise, technical, fast": Terminal, Swiss. "artsy, raw, indie": Brutalist, Retro print.
"human, trustworthy, simple": Scandinavian soft. "story, heritage, tradition": Editorial. "futuristic": Y2K, Type-led
(Gradient mesh only when asked for by name: it is the default look of generated pages).

### Tie-breaks
The client's own material beats any trend: take colour and type from their signs and packaging first. Content decides
next: many good photos lean Editorial or Dark luxury, numbers lean Swiss or Bento, little content leans Type-led. No
budget for photos rules out styles that live on photography. Audience mostly on phones or slow networks caps the motion
tier at 1. Audience in mainland China: system fonts (Google Fonts is blocked), no CDN the page depends on, a calm
version inside in-app browsers, with tier 2 and 3 effects loaded only on desktop and with a time-out fallback.

### Two styles at once
One base style sets layout, type and motion. Borrow at most one layer from a second (Swiss + grain from Retro print,
Editorial + a dark luxury palette). Never two motion languages, never two display families.

## Motion tiers

### Tier 0 to 3
0: CSS only, hovers and simple entrances, no JS libraries. 1: CSS plus GSAP reveals (split text, batch, count-up),
no smooth scroll. 2: tier 1 plus pinned or scrubbed scenes and Lenis on desktop. 3: tier 2 plus one live WebGL layer
(Vanta, a shader background or a GL transition) on pointer devices only. Each kit names its ceiling; go lower when the
audience or content asks. Every tier above 0 gets the reduced-motion switch from motion-stack.md.

## Where to look

### References per style
Own library first: `design search <style word> #<sector>` (captured sites, saved styles, techniques), then `design
mix`. To widen it, by hand: Refero Styles for a style's full tokens (the user links one, it is saved to `styles/`),
21st.dev category pages for ready React sections (free to browse, install with the user's key), recent.design (the old
Godly gallery) and deck.gallery for pictures. A site that fits gets captured with `design add <url>`, so its numbers
are measured, not guessed. Details and limits: sources.md.

## Style kits

### Swiss kit
Signature: text mask on the hero title (CSS `background-clip:text`). Support: blinds between sections, tabular numbers.
Tier 1. Type: one neutral grotesque, flush left, steep scale. Colour: black, white, one primary from the client. Look
at: `#grid #display-type`, museum and studio sites. Avoid: rounded cards, soft shadows, centred hero text.

### Neo-Swiss poster kit
Signature: kinetic typography (GSAP SplitText) on a huge title. Support: variable font animation, still grain. Tier 2.
Type: a big grotesque plus a foreign script used as a shape. Colour: black and white photo, one loud colour, grainy
gradient. Look at: event and music posters. Avoid: more than one loud colour, grain over body text.

### Editorial kit
Signature: mask transition on photos or line draw (GSAP DrawSVG) on one illustration. Support: split text on section
titles, pull quotes. Tier 2 (a pinned story section at most). Type: serif display with a quiet sans, italics for
emphasis. Colour: paper or cream, ink, one muted accent. Look at: `#editorial #caption #restaurant`. Avoid: icons in
circles, card grids for everything.

### Quiet minimal kit
Signature: blur fade on entrance (`magicui:blur-fade`). Support: light sweep, rare. Tier 0 to 1. Type: one family,
small sizes, tracked labels. Colour: tinted neutrals, one soft accent, low-contrast surfaces with real text contrast.
Look at: `#calm #minimal #cafe`. Avoid: gradients, bouncing, more than one accent.

### Brutalist kit
Signature: text scramble (`reactbits:DecryptedText-JS-CSS`). Support: glitch (`reactbits:GlitchText-JS-CSS`) once,
stop-motion `steps()`. Tier 0 to 1. Type: system or mono, raw sizes, underlined links. Colour: browser defaults or one
harsh pair. Look at: artist and zine sites. Avoid: rounding, shadows, smooth easing.

### Neo-brutalism kit
Signature: pop-in with overshoot on cards. Support: wiggle on hover, buttons pressing into their hard shadow. Tier 0.
Type: chunky rounded sans. Colour: flat yellow, pink, mint with black outlines. Look at: `#playful`, playful SaaS and
course sites. Avoid: blur, glass, thin type.

### Bento kit
Signature: spotlight card (`reactbits:SpotlightCard-JS-CSS`) on the tiles. Support: count-up
(`reactbits:CountUp-JS-CSS`), border beam (`magicui:border-beam`) on the one accent tile. Tier 1. Type: one clean sans,
one big number or line per tile. Colour: neutral tiles on a darker ground, one accent tile. Look at: product feature
pages. Avoid: every tile animated, more than six tiles above the fold.

### Glassmorphism kit
Signature: glass panels over a busy backdrop (craft.md "Glass that stays readable"; vanilla pick
`liquidglass:container.js` over a still backdrop, Chrome-only `canvasui:glass-vanilla`). Support: aurora behind. Tier 1
to 3. Type: clean sans, heavier weights for contrast. Colour: saturated backdrop, white glass. Look at: app promos and
music. Avoid: glass on glass, text under 4.5:1 on any panel.

### Neumorphism kit
Signature: a few soft controls (toggles, dials) only. Support: none. Tier 0. Type: rounded sans, strong text contrast.
Colour: one mid-light surface colour for everything. Look at: gadget and settings concepts. Avoid: text inputs, key
buttons or whole pages in it: contrast fails.

### Claymorphism kit
Signature: pop-in with overshoot on puffy cards. Support: wiggle on icons. Tier 0 to 1. Type: rounded friendly sans.
Colour: pastels with inner and soft outer shadows. Look at: kids and education apps. Avoid: thin type, dark mode.

### Dark luxury kit
Signature: slow mask transition or zoom through on large photos (1 s and up). Support: light sweep on one word, split
text by line. Tier 2, tier 3 only for a fog or halo background (Vanta) behind a still hero. Type: high-contrast serif or
thin wide caps, tracked. Colour: warm or green near-black, champagne accent at 10%. Look at: `#luxury #dark
#hospitality`. Avoid: neon accents, busy grids, fast motion.

### Organic kit
Signature: line draw (GSAP DrawSVG) on hand-drawn strokes. Support: liquid motion (`reactbits:GooeyNav-JS-CSS`), wave
text. Tier 1 to 2. Type: soft serif or rounded sans. Colour: clay, sand, olive, oat. Look at: `#organic #bakery #cafe`.
Avoid: hard grids, chrome, glass.

### Retro print kit
Signature: halftone or pixel reveal (`reactbits:HalftoneReveal-JS-CSS`). Support: line boil, stop-motion, still grain.
Tier 1. Type: chunky display serif or condensed grotesque. Colour: two or three spot colours that overprint, off-white
paper. Look at: `#nostalgic`, food and record labels. Avoid: smooth gradients, glass, soft shadows.

### Y2K kit
Signature: holographic foil (`reactbits:HoloCard-JS-CSS`) or light sweep on chrome. Support: ping-pong loops,
kaleidoscope. Tier 2 to 3 (`reactbits:Hyperspeed-JS-CSS` for a launch). Type: wide sans or techno display. Colour:
chrome, iridescent blue and pink, black. Look at: fashion and youth brands. Avoid: muted palettes, serifs.

### Bauhaus kit
Signature: shape morph (GSAP MorphSVG) of circles, squares and triangles. Support: shape transition, repeater. Tier 1
to 2. Type: geometric sans, caps labels. Colour: red, yellow, blue, black on off-white. Look at: culture and
architecture schools. Avoid: gradients, photos as the main structure.

### Memphis kit
Signature: burst or pop-in on scattered shapes. Support: wiggle. Tier 0 to 1. Type: bold rounded sans. Colour: clashing
pastels and brights. Look at: `#playful`, kids and events. Avoid: losing the reading order; keep one clear main action.

### Maximalist kit
Signature: parallax collage layers (`aceternity:hero-parallax` or GSAP scrub). Support: flip
(`reactbits:FlipCard-JS-CSS`), kinetic type. Tier 2. Type: mixed on purpose, one family carries all body text. Colour:
loud but from the content's photos. Look at: fashion and festivals. Avoid: no reading order, three effects at once.

### Type-led kit
Signature: kinetic typography (GSAP SplitText) on scroll, or text mask over video. Support: variable font animation,
zoom through (`gltransitions:transitions/Tunnel.glsl`). Tier 2. Type: one huge display family. Colour: mono plus one
accent. Look at: `#display-type #scroll-scene`, agency sites. Avoid: stock photos, small headlines.

### Terminal kit
Signature: typewriter (`cultui:typewriter`) with a blinking cursor. Support: text scramble, glitch once. Tier 0 to 1.
Type: mono for labels and code, clean sans for reading. Colour: dark ground, one neon accent, muted greys. Look at:
developer tool sites. Avoid: purple-blue gradients, glass cards, emoji icons.

### Gradient mesh kit
Signature: aurora or prism background (`reactbits:Prism-JS-CSS`, paper-design/shaders). Support: light sweep, particles
(light, `magicui:particles`). Tier 1 to 3. Type: clean sans, high contrast over the glow. Colour: two or three hues
that stay saturated through the middle (OKLCH). Look at: SaaS and fintech. Avoid: it by default; it is the most common
generated look of 2026, so only when the brief asks for it.

### Scandinavian soft kit
Signature: blur fade on cards. Support: count-up on a few facts. Tier 0 to 1. Type: humanist or rounded sans, sentence
case. Colour: warm white, birch, pale blue or sage, one deeper tone. Look at: home goods and human banks. Avoid: harsh
black, hard shadows, loud accents.
