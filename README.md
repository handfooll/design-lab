<p align="center"><img src="assets/icon.png" width="120" alt=""></p>

# design-lab

A Claude Code skill that keeps a personal library of website designs, and actually uses it.

Most "make it look good" prompts end with the model guessing. I got tired of that, so this skill does the boring part
properly: it opens a site in your real Safari, measures it, and writes down what it found as numbers. Next time you
build something, it pulls the recipe ("hero media scales .6 → 1 over one screen, power1.out") instead of improvising.

It also knows where the good open-source components live, so a marquee or a text reveal comes from a library someone
tuned for months, adapted to your project's tokens, not invented on the spot.

## What it does

**Capture** a live site: `design add dishoom.com`
- design tokens: colours by painted area, type scale, families, letter-spacing, radii, shadows, containers, breakpoints
- every section top to bottom, the header's sticky behaviour, CTAs and their states
- scroll motion sampled step by step: what moves, from → to, over which scroll range, and the easing curve that fits it best
- one screenshot per screen, plus an export of the page's own JS/CSS/fonts so you can grep the GSAP timeline
- runs in your actual Safari, so Cloudflare walls and logged-in pages are fine

**Analyse** it into `notes.md` and a shared `techniques.md`, every technique tagged and with exact values.

**Mix** sites: `design mix dishoom white-desert` prints their tokens side by side with each one's signature moves, and
the skill keeps mixes sane (one motion language per page, two type families max, colour from one source).

**Primitives**: `design prim find marquee --online`
```
== in your library
  6  design prim show magicui-marquee
== in source indexes
  2  design prim add aceternity:logo-cloud-marquee
  2  design prim add magicui:marquee
  ...
```
Searches about 3,100 components across React Bits, Magic UI, Aceternity, Animate UI, Cult UI, Kokonut UI, Motion
Primitives and Uiverse, plus Vanta (three.js backgrounds), Canvas UI (WebGL effects on real HTML, each in several
builds), GL Transitions (467 shader transitions) and Liquid Glass JS. `prim add` saves one into the library as a card
(effect, licence, stack, motion script, quality gate), `prim lint` flags every colour, size or easing in your code
that skips the project's tokens.

**Craft reference**: `references/craft.md`, 219 short entries, most with real numbers: line height and tracking by size,
OKLCH ramps and a measured accent rule, control heights, layered shadows, timing recipes for modals, popovers and
toasts, 21 named styles (Swiss, editorial, neo-brutalism, bento, dark luxury and so on), 54 named effects with how to
build each on the web, 21 UX laws turned into questions, and a dated list of the tells that make a page look generated.
`design search tabular` or `design search "view transition"` finds them next to your own sites.

**Motion stack**: `references/motion-stack.md` loads GSAP, Lenis and Vanta from pinned CDN versions, turns the
project's easing tokens into GSAP eases, syncs smooth scroll with ScrollTrigger, and has recipes for pinned scenes,
split-text reveals, horizontal sections, Flip layout changes, SVG drawing and live 3D backgrounds, all off under
reduced motion.

**Style map**: `references/style-map.md` reads a brief (sector, audience, tone words, what carries the page, the
client's own material), picks one of the 21 styles, and hands over its kit: the signature effect with a ready-made
pick, supporting effects, a motion tier from CSS-only to WebGL, type, colour, which galleries to look at and what to
avoid. Galleries like recent.design, Refero Styles and deck.gallery are listed for looking, not fetched.

**Review**: write a five-line direction before building, then review the finished page the same way every time: one
verdict (blocked, approve with changes, ship it), a table of fixes by severity with exact before and after values, and
a score-and-fix loop until it stops improving.

## Install

```
/plugin marketplace add handfooll/design-lab
/plugin install design-lab@design-lab
```

Then ask Claude something like "steal the hero from this site" or "find me a ready-made text reveal". The skill also
kicks in on its own before it designs a page. You can call it directly as `/design-lab:design-lab`.

### Getting updates

I push improvements to `main` fairly often, and every commit counts as a new version. Claude Code doesn't auto-update
community marketplaces unless you say so, so flip it on once:

`/plugin` → **Marketplaces** → **design-lab** → turn on auto-update

or put this in `~/.claude/settings.json` (same thing, survives reinstalls):

```json
{
  "extraKnownMarketplaces": {
    "design-lab": {
      "source": { "source": "github", "repo": "handfooll/design-lab" },
      "autoUpdate": true
    }
  }
}
```

Manual update any time: `/plugin marketplace update design-lab`.

### Requirements

- macOS with Safari, and Safari → Develop → **Allow JavaScript from Apple Events** turned on (capture drives Safari
  through AppleScript)
- Python 3 and zsh, both already on a Mac. No pip installs, no node_modules.
- Optional: put the CLI on your PATH so you can run it yourself too

```sh
ln -s ~/.claude/plugins/marketplaces/design-lab/skills/design-lab/scripts/design ~/.local/bin/design
```

(the exact plugin path can differ; `find ~/.claude/plugins -name design -path '*design-lab*'` finds it)

The library lives in `~/design-library` (override with `DESIGN_LIBRARY`). It's yours and stays local.

## How it's put together

```
skills/design-lab/
  SKILL.md                 the workflow Claude follows
  scripts/design           CLI (zsh): add, list, show, search, mix, open, prim
  scripts/dl.py            everything with logic in it (python, stdlib only)
  scripts/safari           small Safari driver: tabs, js, resources, storage, export
  scripts/probe.js         token/section/component probe, injected into the page
  scripts/snap.js          per-scroll-position snapshot for the motion sampler
  references/              note + technique templates, primitive card, sources table,
                           a starter tokens.css, a font-picking guide, the craft reference
evals/                     does the skill load when it should, and what a review catches (paid, run by hand)
```

About 800 lines of scripts. `python3 skills/design-lab/scripts/dl.py selftest` checks the easing fit, pin detection,
registry parsing, the fetch allowlist (redirects included), slug handling and the token lint, all offline. CI runs it
on every push, plus syntax checks on the shell and JS, a check that the manifests haven't drifted, and a skill lint
(description length, links, long references carry a contents line, craft entries short enough for search).

Primitive sources are one markdown table in `references/sources.md`. The CLI reads that table, so when a registry
moves I fix one line, not the code.

## Ground rules it follows

- Techniques, layouts, timings and type scales are fair game to learn from. Logos, copy, photos and paid fonts aren't.
- Only free tiers of component libraries, under the licence written on the card. Paid blocks are never fetched.
- Fetched code is treated as untrusted: https only, hosts from the sources table only, size-capped, stored and read,
  never executed by the CLI.
- It says what was measured and what was guessed.

## Credits

The component libraries above belong to their authors; check each one's licence before shipping.

## License

MIT