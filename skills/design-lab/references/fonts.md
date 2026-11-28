# Picking fonts

Use when a build needs type and no captured site settles it.

## Decision tree

1. **Does the client have a font in the brand book?**
   - Yes → do they own a licence, or is it free? Yes → use the client's font. No → go to step 2.
   - No → go to step 2.
2. **Is there a budget for buying a font?**
   - Yes → choose from paid and free.
   - No → free fonts only.
3. **Look at the font in the client's logo.**
   - Does it work for headings (readable, has the language you need, Cyrillic and so on)? → Use it for headings,
     then choose a body font by the pairing methods below.
   - It doesn't (no font, a hand-drawn logo, etc.) → are there fonts with similar character?
     - Yes → take the similar one.
     - No → choose by the brand's character and by the audience.

## Pairing methods

- **Size contrast**: one family, headings much larger than text.
- **Size + weight contrast**: same family, bold display vs regular text.
- **Size + style contrast**: e.g. a serif or italic display over a sans text.
- **Similar form**: two families with close proportions and shapes.
- **Never pair two decorative (display) fonts. Never use a decorative font for body text.**
- At most two families per page, normally from one source (see SKILL.md mixing rules).

## Main (body) font by project type

The longer people stay on a page, the more readable the body font must be.

| project | candidates (licence: check before client use unless marked) |
|---|---|
| landing page (more character allowed) | Random Grotesque Spacious, Kyiv Type Sans, Playfair Display (Google Fonts, OFL), Atyp, Gosha Sans, Neue Machina |
| corporate site, shop (classic, readable) | PT Root UI (ParaType, free), TT Norms, Prata (Google Fonts), Golos Text (Google Fonts), PT Astra Serif / PT Astra Sans (ParaType, free), Manrope (Google Fonts) |
| interfaces (long sessions; figures and contrast matter) | Manrope, Roboto Flex, Inter Tight (all Google Fonts, OFL) |

Free variable fonts she recommends:
- Roboto Flex: the widest range of axes.
- IBM Plex Sans: universal.
- Nunito Sans: soft and friendly.
- Merriweather: readable serif.
- Fira Sans: technical.
- PT Root UI.
- Manrope.
- Geist and its serif cut, Geist from Vercel (OFL).

## Licences

- Font licences come in types: **desktop** (Photoshop/Figma, print), **web** (`@font-face` on a site, often
  priced by page views), **app / mobile** (embedded in iOS/Android), **ePub**. A web build needs the web licence.
- A font found on Behance or in VK is not free until you've checked its licence. Google Fonts are almost always OFL.
- The contract should say the **client buys the fonts** (and stock assets), and the client must be told.
  Otherwise a licence-holder's letter is the designer's problem.
- In a primitive's card, name the substitute when the source used a paid font.
