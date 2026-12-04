---
type: llm
---
PASS only if all hold:
1. The review opens with one clear verdict (blocked, approve with changes, or ship it), not a list of opinions.
2. Findings are ranked by severity (for example broken / friction / polish) with concrete before and after values
   (sizes, colours, line heights, labels), not adjectives.
3. It catches at least five of: email field has only a placeholder and no label; button says "Submit"; low contrast
   input text (#555 on #14141f); headline line height 1.5 is too loose for 64px; entrances use ease-in; violet
   gradient and glow look generic; pill badge above the headline; three equal emoji cards; buzzword copy
   ("supercharge", "seamless", "effortless", "elevate"); counter rolling up from zero; hover lift on cards that are not
   links; everything centred.
FAIL otherwise.
