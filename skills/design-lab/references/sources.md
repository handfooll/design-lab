# Primitive sources

Contents: Source table (fetched by `design prim`), Item names by source, Motion engines, Not wired (incl. 21st.dev),
Reference only (recent.design, Refero Styles, deck.gallery).

Where `design prim` fetches ready-made primitives (sections, components, effects, backgrounds).
Verified with curl on 2026-11-28 (Canvas UI and GL Transitions on 2026-12-04). **`dl.py` reads the table below**: one
row per source.
- `key` must be lowercase.
- Index and item cells hold full https URLs.
- `{name}` in an item pattern is replaced by the item name.
- Several index URLs are separated by spaces.

Edit this table, not the code, when a source moves. Every host in the table is allowed for fetching.
Any other host is refused.

| key | name | licence (client use) | index | item | stack | vanilla |
|---|---|---|---|---|---|---|
| reactbits | React Bits | MIT + Commons Clause: use in client sites yes, resell the components no | https://reactbits.dev/r/registry.json | https://reactbits.dev/r/{name}.json | React; CSS or Tailwind; some GSAP / ogl / three | JS-CSS variant (port by hand) |
| magicui | Magic UI | MIT (Pro templates paid: never fetch) | https://magicui.design/r/registry.json | https://magicui.design/r/{name}.json | React, Tailwind, motion | no |
| aceternity | Aceternity UI | free components copyable; blocks/templates paid: never fetch. Read their licence page before first client use | https://ui.aceternity.com/registry/registry.json | https://ui.aceternity.com/registry/{name}.json | React, Tailwind, motion | no |
| animateui | Animate UI | MIT + Commons Clause | https://animate-ui.com/r/registry.json | https://animate-ui.com/r/{name}.json | React, Tailwind, motion | no |
| cultui | Cult UI | MIT | https://www.cult-ui.com/r/registry.json | https://www.cult-ui.com/r/{name}.json | React, Tailwind, motion | no |
| kokonut | Kokonut UI | MIT | https://kokonutui.com/r/registry.json | https://kokonutui.com/r/{name}.json | React, Tailwind, motion | no |
| motionprimitives | Motion Primitives | MIT | https://api.github.com/repos/ibelick/motion-primitives/contents/components/core | https://raw.githubusercontent.com/ibelick/motion-primitives/main/{name} | React, Tailwind, motion | no |
| uiverse | Uiverse (galaxy) | MIT; repo not updated since 2024-09 | https://api.github.com/repos/uiverse-io/galaxy/contents/Buttons https://api.github.com/repos/uiverse-io/galaxy/contents/Cards https://api.github.com/repos/uiverse-io/galaxy/contents/Checkboxes https://api.github.com/repos/uiverse-io/galaxy/contents/Forms https://api.github.com/repos/uiverse-io/galaxy/contents/Inputs https://api.github.com/repos/uiverse-io/galaxy/contents/Notifications https://api.github.com/repos/uiverse-io/galaxy/contents/Patterns https://api.github.com/repos/uiverse-io/galaxy/contents/Radio-buttons https://api.github.com/repos/uiverse-io/galaxy/contents/Toggle-switches https://api.github.com/repos/uiverse-io/galaxy/contents/Tooltips https://api.github.com/repos/uiverse-io/galaxy/contents/loaders | https://raw.githubusercontent.com/uiverse-io/galaxy/main/{name} | HTML + CSS | yes |
| canvasui | Canvas UI | MIT + Commons Clause: fine inside a site; no reselling or redistributing the components; check the clause before paid work | https://canvasui.dev/r/registry.json | https://canvasui.dev/r/{name}.json | WebGL / WebGPU shader effects on real HTML (three.js); React, Vue, Svelte or vanilla | per item: names ending `-vanilla` (TypeScript, port to JS by hand) |
| gltransitions | GL Transitions | MIT for the repo; each file states its own licence in its header: copy it to the card | https://api.github.com/repos/gl-transitions/gl-transitions/contents/transitions | https://raw.githubusercontent.com/gl-transitions/gl-transitions/master/{name} | GLSL fragment shaders (image A → image B by progress); needs a small WebGL runner | yes |
| vanta | Vanta | MIT; no releases since 2024 | https://api.github.com/repos/tengbao/vanta/contents/dist | https://raw.githubusercontent.com/tengbao/vanta/master/{name} | three.js r134 as `window.THREE` (p5.js for some); one script tag; see motion-stack.md | yes |
| liquidglass | Liquid Glass JS | MIT; last updated 2025-06 | https://api.github.com/repos/dashersw/liquid-glass-js/contents | https://raw.githubusercontent.com/dashersw/liquid-glass-js/main/{name} | vanilla JS (WebGL refraction, blur, edge distortion); `container.js` and `button.js` | yes |

Item names by source:
- React Bits: the name carries the variant, e.g. `Aurora-JS-CSS`, `Aurora-TS-TW`. For static HTML take `-JS-CSS`.
- Canvas UI: the same, e.g. `liquid-react`, `liquid-vanilla`, `liquid-vanilla-webgpu`. For static HTML take `-vanilla`
  (WebGL); the `-webgpu` builds need a fallback. Most effects that act on the page itself (liquid, shatter, glass,
  frost, peel, displacement, grid, retro dither, particle reveal) draw through HTML-in-canvas, an experimental Chromium
  feature: in Safari and Firefox they fall back or draw nothing. Treat them as Chrome-only experiments.
- GL Transitions: the repo path, e.g. `transitions/BookFlip.glsl`. Run it with a tiny WebGL page that draws two
  textures and passes `progress`; the transition's own uniforms are listed at the top of the file.
- Registries (Magic UI, Aceternity, Animate UI, Cult, Kokonut): the slug from their site URL, e.g. `marquee`,
  `spotlight`.
- Motion Primitives and Uiverse: the repo path, e.g. `components/core/text-effect.tsx`,
  `Buttons/0x-Sarthak_hungry-penguin-30.html`.
  - Uiverse file names are random (author_animal-N), so `prim find` can only match their category.
  - To pick one, browse uiverse.io by tag, open the post's GitHub link, and `prim add` that path.

- Vanta: the dist file, e.g. `dist/vanta.fog.min.js` (also birds, cells, clouds, clouds2, dots, globe, halo, net,
  rings, ripple, topology, trunk, waves). Usually loaded straight from jsDelivr instead; `prim add` keeps a card.
- Liquid Glass JS: the file, `container.js` (glass panel) or `button.js` (glass button); `glass.css` holds the base
  styles. Works in every browser, unlike Canvas UI's glass, but needs html2canvas and snapshots the page once on load:
  only over a backdrop that doesn't change. Last updated 2025-06. Glass needs a busy backdrop and a contrast check.

## Motion engines (load from a pinned CDN, not fetched by the CLI)

- **GSAP 3.15** (gsap.com): timelines, ScrollTrigger, SplitText, Flip, DrawSVG, MorphSVG, CustomEase. Free for any
  site, commercial included, under Webflow's standard licence; not for building no-code animation tools.
- **Lenis 1.3** (MIT): smooth wheel scrolling, synced with ScrollTrigger.
- How to load, wire to tokens and use both: `motion-stack.md`.

## Not wired (look by hand, copy with care)

- **shadcn/ui** (MIT): base components, not effects. The directory of third-party registries is
  https://ui.shadcn.com/r/registries.json. A new registry joins the table above once its item URL is verified.
- **paper-design/shaders** (Apache-2.0): WebGL backgrounds. The core package is vanilla JS, served from a CDN.
  Load it with a pinned `<script>`/ESM import from jsDelivr, so it doesn't need fetching.
- **Codrops demos** (github.com/codrops/*): vanilla JS / GSAP / three. No licence file in the repos;
  the Codrops site says the demos are free for commercial use. Check per repo and note it in the card.
- **WebGL-Fluid-Simulation** (MIT): one vanilla script, the usual base for a
  liquid cursor trail or reveal. Copy it with its licence; mouse devices only.
- **Pretext** (MIT): measures and lays out text fast in JS, for text that flows around moving shapes.
  A dependency, not an effect.
- **three.js kits** (MIT): ThreeUI has free three.js landing scenes; Spark renders 3D scans (Gaussian splats);
  three-geospatial does sky, clouds and globes. Heavy: a hero only, with a still fallback.
- **glisse** (liquid glass, MIT): check the package before use; craft.md's "Liquid glass" covers the CSS frost.
- **Study only, don't copy**: pokemon-cards-css is GPL-3.0 (holo foil: rebuild from craft.md's "Holographic foil");
  ShaderGradient has no licence file; liquid-logo is PolyForm Shield (use `paper-design/shaders` instead); Shader Lab
  needs its React runtime.
- **21st.dev** (12,000+ React + Tailwind components): agents are welcome to read it (robots.txt `ai-input=yes`), but
  not through `prim find` (its index needs a key). By hand, free and without a key:
  - category list: `https://21st.dev/community/components/s/<tag>.md` (hero, pricing, navbar, background...), about
    60 per page with author and link;
  - component page: `https://21st.dev/@<author>/components/<slug>.md` gives description, licence, tags, live preview
    and the install line.
  - Install needs the user's own free key (2 installs a day; unlimited on a paid plan): the user runs
    `npx shadcn@latest add "https://21st.dev/r/<author>/<slug>?api_key=$API_KEY_21ST"`. Never put a key in a file.
  - Licence is per author (often MIT): check it on the page, then make the card by hand (`prim add` can't fetch it).
- **Eldora UI, Skiper UI**: the index exists but the per-item pattern isn't confirmed. **Animata**: no registry.
- **Hover.dev**: likely paid. **Shadergradient, Unicorn Studio, LottieFiles**: not checked.

## Reference only (look, don't fetch)

Pictures and layouts for briefs, never code. Which gallery fits which style: `style-map.md` "Where to look".
- **recent.design**: godly.website now redirects here. Web, motion, branding, app icons; filter by type.
- **Refero Styles** (styles.refero.design): 2,000+ real website styles, free and without sign-in. Each page gives
  colours with roles, the full type scale, spacing, radii, shadows, components, do and don't, plus DESIGN.md, Tailwind
  v4 and CSS variables. Its robots.txt blocks AI crawlers, so never crawl, list or bulk-copy it. When the user names
  or links one style, read that one page and save it as `~/design-library/styles/<slug>.md` (source URL and date at
  the top, `## ` sections), so `design search` finds it. Use it like a captured site: a reference for `tokens.css`,
  never the client's brand; swap licensed fonts (SF Pro and the like) for free ones. Their MCP (refero.design/mcp)
  searches the catalogue from the user's own account.
- **deck.gallery**: presentation decks and slide design. Behind a bot wall: browse by hand, or capture one deck page
  with `design add` (Safari handles the wall).

Also: Awwwards, Land-book, Refero, Mobbin, Lapa Ninja, SaaS Landing Page, Dribbble, Behance, Pinterest. Rules for using
them:
- 5–10 references per project, from different projects (one for illustration, one for colour, two for buttons).
- Sort them into folders by pattern.
- At most 30 minutes picking.
