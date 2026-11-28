# Primitive sources

Where `design prim` fetches ready-made primitives (sections, components, effects, backgrounds).
Verified with curl on 2026-11-28. **`dl.py` reads the table below**: one row per source.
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

Item names by source:
- React Bits: the name carries the variant, e.g. `Aurora-JS-CSS`, `Aurora-TS-TW`. For static HTML take `-JS-CSS`.
- Registries (Magic UI, Aceternity, Animate UI, Cult, Kokonut): the slug from their site URL, e.g. `marquee`, `spotlight`.
- Motion Primitives and Uiverse: the repo path, e.g. `components/core/text-effect.tsx`,
  `Buttons/0x-Sarthak_hungry-penguin-30.html`.
  - Uiverse file names are random (author_animal-N), so `prim find` can only match their category.
  - To pick one, browse uiverse.io by tag, open the post's GitHub link, and `prim add` that path.

## Not wired (look by hand, copy with care)

- **shadcn/ui** (MIT): base components, not effects. The directory of third-party registries is
  https://ui.shadcn.com/r/registries.json. A new registry joins the table above once its item URL is verified.
- **paper-design/shaders** (Apache-2.0): WebGL backgrounds. The core package is vanilla JS, served from a CDN.
  Load it with a pinned `<script>`/ESM import from jsDelivr, so it doesn't need fetching.
- **Codrops demos** (github.com/codrops/*): vanilla JS / GSAP / three. No licence file in the repos;
  the Codrops site says the demos are free for commercial use. Check per repo and note it in the card.
- **21st.dev**: the registry answers 403 without an account; Magic MCP needs an API key. Skipped.
- **Eldora UI, Skiper UI**: the index exists but the per-item pattern isn't confirmed. **Animata**: no registry.
- **Hover.dev**: likely paid. **Shadergradient, Unicorn Studio, LottieFiles**: not checked.

## Reference only (look, don't fetch)

Pictures and layouts for briefs, never code: Godly, Awwwards, Land-book, Refero, Mobbin, Lapa Ninja, SaaS Landing Page,
Dribbble, Behance, Pinterest. Rules for using them:
- 5–10 references per project, from different projects (one for illustration, one for colour, two for buttons).
- Sort them into folders by pattern.
- At most 30 minutes picking.
