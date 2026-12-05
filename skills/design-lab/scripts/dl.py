#!/usr/bin/env python3
"""design-lab helper: turns raw captures into readable files and queries the library.

  dl.py scrub   <site-dir>            remove page text and media references from record.json + samples.json
  dl.py motion  <site-dir>            samples.json -> motion.md (what moves, when, how far, which easing)
  dl.py summary <site-dir>            record.json  -> summary.md (palette, type, shape, motion setup, sections)
  dl.py index   <library>             rebuild index.json from every site
  dl.py list    <library>
  dl.py search  <library> <words...>  rank sites + techniques by the words
  dl.py mix     <library> <slugs...>  side-by-side token sheet + signature techniques of several sites
  dl.py selftest                      check the easing fit, pin detection, primitive parsing and token lint offline

  dl.py prim-find <library> [--stack html|react] [--online] [--refresh] <words...>
                                      search saved primitives, then cached source indexes (references/sources.md)
  dl.py prim-add  <library> <source:name | https-url> [slug]   fetch a primitive into primitives/<slug>/
  dl.py prim-list <library>
  dl.py prim-lint <files...>          literals that bypass tokens.css (colours, sizes, easings, durations)
"""
import json, math, os, re, sys, glob, urllib.request, urllib.parse, urllib.error

CURVES = {
    'linear': lambda x: x,
    'power1.out (ease-out quad)': lambda x: 1 - (1 - x) ** 2,
    'power2.out (ease-out cubic)': lambda x: 1 - (1 - x) ** 3,
    'power3.out (ease-out quart)': lambda x: 1 - (1 - x) ** 4,
    'power1.in': lambda x: x * x,
    'power1.inOut': lambda x: 2 * x * x if x < .5 else 1 - (-2 * x + 2) ** 2 / 2,
    'power2.inOut': lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2,
}

def matrix(t):
    """CSS transform -> (scaleX, scaleY, tx, ty, rotate_deg); 'none' -> identity."""
    if not t or t == 'none': return (1.0, 1.0, 0.0, 0.0, 0.0)
    n = [float(v) for v in re.findall(r'-?[\d.]+(?:e-?\d+)?', t.split('(', 1)[1])]
    if t.startswith('matrix3d'): a, b, c, d, tx, ty = n[0], n[1], n[4], n[5], n[12], n[13]
    else: a, b, c, d, tx, ty = n[:6]
    return (math.hypot(a, b), math.hypot(c, d), tx, ty, math.degrees(math.atan2(b, a)))

def fit_curve(xs, ys):
    """Best CSS/GSAP easing for a monotone change; xs, ys already normalised to 0..1."""
    best = None
    for name, f in CURVES.items():
        err = math.sqrt(sum((f(x) - y) ** 2 for x, y in zip(xs, ys)) / len(xs))
        if best is None or err < best[1]: best = (name, err)
    return best

def series_changes(samples, idx, key, get):
    vals = [(s['y'], get(s['els'][idx])) for s in samples if idx < len(s['els'])]
    nums = [v for _, v in vals if v is not None]
    if len(nums) < 3 or max(nums) - min(nums) < 1e-3: return None
    ys = [y for y, _ in vals]; vs = [v for _, v in vals]
    moving = [k for k in range(1, len(vs)) if abs(vs[k] - vs[k - 1]) > 1e-3]
    a, b = moving[0] - 1, moving[-1]
    seg_y, seg_v = ys[a:b + 1], vs[a:b + 1]
    span_y = seg_y[-1] - seg_y[0] or 1
    out = {'key': key, 'from': round(seg_v[0], 4), 'to': round(seg_v[-1], 4), 'startY': seg_y[0], 'endY': seg_y[-1]}
    if seg_v[-1] != seg_v[0] and len(seg_v) >= 4:
        xs = [(y - seg_y[0]) / span_y for y in seg_y]; nv = [(v - seg_v[0]) / (seg_v[-1] - seg_v[0]) for v in seg_v]
        if all(-0.05 <= v <= 1.05 for v in nv):
            name, err = fit_curve(xs, nv); out['ease'] = f'{name} (rmse {err:.3f})'
    out['samples'] = ' '.join(f'{y}:{round(v, 3)}' for y, v in zip(seg_y, seg_v))[:400]
    return out

def pinned_ranges(samples, idx):
    """Scroll ranges where a non-fixed element keeps its viewport top while the page moves (sticky/pinned)."""
    pts = [(s['y'], s['els'][idx]['rect'][1], s['els'][idx]['position']) for s in samples if idx < len(s['els'])]
    first = samples[0]['els'][idx] if idx < len(samples[0]['els']) else {}
    if first.get('inFixed') or any(s['els'][idx]['rect'][2] * s['els'][idx]['rect'][3] == 0 for s in samples if idx < len(s['els'])): return []
    if not pts or pts[0][2] == 'fixed': return []
    out, start = [], None
    for k in range(1, len(pts)):
        held = pts[k][0] != pts[k - 1][0] and abs(pts[k][1] - pts[k - 1][1]) < 2
        if held and start is None: start = pts[k - 1]
        if (not held or k == len(pts) - 1) and start is not None:
            end = pts[k] if held else pts[k - 1]
            if end[0] - start[0] > 50: out.append((start[0], end[0], start[1]))
            start = None
    return out

def motion(site):
    samples = json.load(open(os.path.join(site, 'samples.json')))
    samples = [s for s in samples if s.get('els')]
    if not samples: open(os.path.join(site, 'motion.md'), 'w').write('# Motion\n\nNo samples captured.\n'); return
    samples.sort(key=lambda s: s['y'])
    vh = samples[0]['vh']
    getters = {
        'scale': lambda e: round(matrix(e['transform'])[0], 4), 'translateX': lambda e: round(matrix(e['transform'])[2], 1),
        'translateY': lambda e: round(matrix(e['transform'])[3], 1), 'rotate': lambda e: round(matrix(e['transform'])[4], 2),
        'opacity': lambda e: float(e['opacity']), 'radius': lambda e: float(re.findall(r'[\d.]+', e['radius'] or '0')[0] if re.findall(r'[\d.]+', e['radius'] or '0') else 0),
        'width': lambda e: e['rect'][2],
    }
    lines = [f'# Motion\n\nViewport {samples[0]["vw"]}x{vh}; {len(samples)} samples from y={samples[0]["y"]} to y={samples[-1]["y"]} '
             f'({samples[-1]["y"] / vh:.1f} screens). Positions are scrollY in px; divide by {vh} for screens.\n',
             '## Scroll-driven changes\n', '| element | text | property | from → to | scroll range (screens) | easing fit | samples |', '|---|---|---|---|---|---|---|']
    found = 0
    for idx, el in enumerate(samples[0]['els']):
        for key, g in getters.items():
            if key == 'width' and any(r for r in ()): continue
            try: ch = series_changes(samples, idx, key, g)
            except (IndexError, ValueError, KeyError): ch = None
            if not ch: continue
            if key == 'width' and el['transform'] != 'none': continue  # width change caused by the transform
            found += 1
            lines.append(f"| `{el['name']}` | {el['text'][:30]} | {key} | {ch['from']} → {ch['to']} | {ch['startY']}–{ch['endY']} ({ch['startY']/vh:.2f}–{ch['endY']/vh:.2f}) | {ch.get('ease', '-')} | {ch['samples'][:160]} |")
        for key in ('clip', 'bg', 'color', 'filter', 'visibility'):
            vals = [(s['y'], s['els'][idx][key]) for s in samples if idx < len(s['els'])]
            seen = []
            for y, v in vals:
                if not seen or seen[-1][1] != v: seen.append((y, v))
            if len(seen) > 1:
                found += 1
                steps = ' → '.join(f'{v} @{y}' for y, v in seen[:6])
                lines.append(f"| `{el['name']}` | {el['text'][:30]} | {key} | {steps[:220]} | | | |")
    if not found: lines.append('| (nothing scroll-driven detected in the sampled range) | | | | | | |')
    lines += ['', '## Pinned / sticky ranges\n', '| element | held from → to (px) | screens held | viewport top |', '|---|---|---|---|']
    pins = 0; seen_pins = set()
    for idx, el in enumerate(samples[0]['els']):
        for a, b, top in pinned_ranges(samples, idx):
            if (el['name'], a, b) in seen_pins: continue
            seen_pins.add((el['name'], a, b)); pins += 1; lines.append(f"| `{el['name']}` {el['text'][:24]} | {a} → {b} | {(b - a) / vh:.2f} | {top}px |")
    if not pins: lines.append('| none detected | | | |')
    lines += ['', '_Easing fit compares the normalised change with GSAP/CSS curves; a sampled scrub lag (e.g. scrub:1) can bend it toward ease-out. '
              'Reveal-on-enter (IntersectionObserver) animations play on time, not scroll: they show up as one opacity/translate step, not a curve._\n']
    open(os.path.join(site, 'motion.md'), 'w').write('\n'.join(lines))

def summary(site):
    r = json.load(open(os.path.join(site, 'record.json')))
    c, t, m, L = r['colour'], r['type'], r['motion'], r['layout']
    libs = {k: v for k, v in m['libs'].items() if v not in (None, False, 0, [])}
    md = [f"# {r['title']}\n", f"{r['url']} · viewport {r['viewport'][0]}x{r['viewport'][1]} · {r['screens']} screens tall · measured {r['measuredAt'][:10]}\n",
          '## Colour (backgrounds by painted area, then text)', *[f'- bg `{v}` ×{n}' for v, n in c['backgroundsByArea'][:8]], *[f'- text `{v}` ×{n}' for v, n in c['text'][:5]],
          '\n## Type', '- families in use: ' + ', '.join(f'{v} ({n})' for v, n in t['familiesInUse']), '- sizes: ' + ', '.join(f'{v}×{n}' for v, n in t['sizes'][:12]),
          '- letter-spacing: ' + ', '.join(f'{v}×{n}' for v, n in t['letterSpacing'][:6]), '- transforms: ' + ', '.join(f'{v}×{n}' for v, n in t['transforms']),
          *[f"- {role}: {json.dumps({k: v for k, v in s.items() if k != 'sample'}, ensure_ascii=False)} — “{s.get('sample', '')}”" for role, s in t['roles'].items()],
          '\n## Shape', '- radii: ' + ', '.join(f'{v}×{n}' for v, n in r['shape']['radii']), '- shadows: ' + ('; '.join(f'{v}×{n}' for v, n in r['shape']['shadows']) or 'none'),
          '\n## Motion setup', '- libraries: ' + json.dumps(libs, ensure_ascii=False)[:600], '- transitions: ' + '; '.join(f'{v}×{n}' for v, n in m['transitions'][:8]),
          '- timing functions: ' + ', '.join(f'{v}×{n}' for v, n in m['timing']), '- keyframes: ' + ', '.join(m['keyframes'].keys()) if m['keyframes'] else '- keyframes: (none readable)',
          '\n## Layout', *[f"- page layer {l['layer']}: {l['position']} {l['background'][:200]} ({l['attachment']})" for l in L.get('pageLayers', [])], '- containers: ' + ', '.join(f'{v}×{n}' for v, n in L['containers']), '- breakpoints: ' + ', '.join(L['breakpoints'][:14]), '- header: ' + json.dumps(L['header'], ensure_ascii=False)[:400],
          *[f"- sticky/fixed: {s['el']} {s['position']} top={s['top']} {s['size']}" for s in L['sticky'][:8]],
          '\n## Sections (top → bottom)', '| # | height (screens) | heading | bg | img | video | sticky |', '|---|---|---|---|---|---|---|',
          *[f"| {i} | {s['heightVh']} | {s['heading'] or s['text'][:50]} | `{s['bg']}` | {s['images']} | {s['videos']} | {s['sticky']} |" for i, s in enumerate(r['sections'])],
          '\n## Components', *[f"- CTA “{b['text']}”: {json.dumps({k: v for k, v in b.items() if k not in ('el', 'text')}, ensure_ascii=False)[:300]}" for b in r['components']['ctas'][:5]],
          '- images: ' + str(r['components']['images']), *[f'- video: {v}' for v in r['components']['videos'][:3]]]
    open(os.path.join(site, 'summary.md'), 'w').write('\n'.join(md) + '\n')

def sites(lib):
    return sorted(d for d in glob.glob(os.path.join(lib, 'sites', '*')) if os.path.isfile(os.path.join(d, 'record.json')))

def tags_of(site):
    p = os.path.join(site, 'notes.md')
    return sorted(set(re.findall(r'(?<![\w&])#([a-z][\w-]+)', re.sub(r'<!--.*?-->', '', open(p).read(), flags=re.S)))) if os.path.exists(p) else []

def index(lib):
    out = []
    for d in sites(lib):
        r = json.load(open(os.path.join(d, 'record.json')))
        notes = os.path.join(d, 'notes.md'); analysed = os.path.exists(notes) and 'TODO' not in open(notes).read()
        out.append({'slug': os.path.basename(d), 'url': r['url'], 'title': r['title'], 'measured': r['measuredAt'][:10], 'analysed': analysed, 'tags': tags_of(d),
                    'fonts': [f for f, _ in r['type']['familiesInUse'][:3]], 'bg': [v for v, _ in r['colour']['backgroundsByArea'][:3]],
                    'libs': [k for k, v in r['motion']['libs'].items() if v not in (None, False, 0, [])]})
    json.dump(out, open(os.path.join(lib, 'index.json'), 'w'), ensure_ascii=False, indent=1)
    return out

def list_(lib):
    for s in index(lib):
        print(f"{s['slug']:<22} {'analysed' if s['analysed'] else 'NOT ANALYSED':<13} {', '.join(s['fonts'])[:40]:<40} {' '.join('#' + t for t in s['tags'])[:80]}")
    if prims(lib): print(f'\n+ {len(prims(lib))} primitive(s): design prim list')

def search(lib, words):
    words = [w.lower() for w in words]; hits = []
    files = [(os.path.basename(d), f) for d in sites(lib) for f in glob.glob(os.path.join(d, '*.md'))] + [('library', os.path.join(lib, 'techniques.md'))] \
          + [('primitive ' + os.path.basename(d), os.path.join(d, 'card.md')) for d in prims(lib)] \
          + [('style', f) for f in sorted(glob.glob(os.path.join(lib, 'styles', '*.md')))] \
          + [('reference', os.path.join(SKILL_DIR, 'references', f)) for f in ('craft.md', 'motion-stack.md', 'style-map.md')]
    for slug, f in files:
        if not os.path.exists(f): continue
        for block in re.split(r'\n(?=#{2,3} )', open(f).read()):
            score = sum(block.lower().count(w) for w in words)
            if score: hits.append((score, slug, os.path.basename(f), block.strip()[:600]))
    for score, slug, fname, block in sorted(hits, reverse=True)[:12]:
        print(f'\n=== {slug}/{fname} (score {score})\n{block}')
    if not hits: print('no matches')

def mix(lib, slugs):
    prim_slugs = [s for s in slugs if not os.path.isdir(os.path.join(lib, 'sites', s)) and os.path.isfile(os.path.join(lib, 'primitives', s, 'card.md'))]
    slugs = [s for s in slugs if s not in prim_slugs]
    missing = [s for s in slugs if not os.path.isfile(os.path.join(lib, 'sites', s, 'record.json'))]
    if missing: raise SystemExit(f'not in the library: {", ".join(missing)} (design list / design prim list)')
    if slugs: mix_sites(lib, slugs)
    for slug in prim_slugs:  # primitives have no measured tokens: show the card head (effect, stack, motion script)
        card = open(os.path.join(lib, 'primitives', slug, 'card.md')).read()
        print(f'\n### primitive {slug}\n' + '\n'.join(card.splitlines()[:12]))
        ms = re.search(r'## Motion script\n(?:<!--.*?-->\n)?(.*?)\n', card, re.S)
        if ms: print('- motion: ' + ms.group(1))

def mix_sites(lib, slugs):
    rows = []
    for slug in slugs:
        d = os.path.join(lib, 'sites', slug); r = json.load(open(os.path.join(d, 'record.json')))
        notes = open(os.path.join(d, 'notes.md')).read() if os.path.exists(os.path.join(d, 'notes.md')) else ''
        sig = re.search(r'## Signature moves?\n(.*?)(\n## |\Z)', notes, re.S)
        rows.append((slug, r, sig.group(1).strip() if sig else '(no notes yet: analyse first)'))
    print('| | ' + ' | '.join(s for s, _, _ in rows) + ' |'); print('|---' * (len(rows) + 1) + '|')
    def row(label, f): print(f'| {label} | ' + ' | '.join(f(r).replace('|', '/')[:120] for _, r, _ in rows) + ' |')
    row('backgrounds', lambda r: ', '.join(v for v, _ in r['colour']['backgroundsByArea'][:4]))
    row('text colours', lambda r: ', '.join(v for v, _ in r['colour']['text'][:3]))
    row('fonts', lambda r: ', '.join(v for v, _ in r['type']['familiesInUse'][:3]))
    row('type sizes', lambda r: ', '.join(v for v, _ in r['type']['sizes'][:8]))
    row('letter-spacing', lambda r: ', '.join(v for v, _ in r['type']['letterSpacing'][:4]))
    row('radii', lambda r: ', '.join(v for v, _ in r['shape']['radii'][:4]) or '0')
    row('motion libs', lambda r: ', '.join(k for k, v in r['motion']['libs'].items() if v not in (None, False, 0, [])))
    row('timing', lambda r: ', '.join(v for v, _ in r['motion']['timing'][:3]))
    row('container', lambda r: ', '.join(v for v, _ in r['layout']['containers'][:2]))
    row('length', lambda r: f"{r['screens']} screens, {len(r['sections'])} sections")
    for slug, _, sig in rows: print(f'\n### {slug} — signature moves\n{sig}')

# ---------- primitives: ready-made components/effects fetched from the sources in references/sources.md ----------
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEM_CAP, INDEX_CAP = 2_000_000, 8_000_000

def load_sources(path=None):
    """The table in references/sources.md -> {key: {name, licence, index: [urls], item, stack, vanilla}}."""
    out = {}
    for line in open(path or os.path.join(SKILL_DIR, 'references', 'sources.md')):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) == 7 and re.fullmatch(r'[a-z][a-z0-9-]*', cells[0]) and cells[0] != 'key':
            out[cells[0]] = {'key': cells[0], 'name': cells[1], 'licence': cells[2], 'index': [u for u in cells[3].split() if u.startswith('https://')],
                             'item': cells[4], 'stack': cells[5], 'vanilla': cells[6]}
    return out

def allowed_hosts(srcs):
    return {urllib.parse.urlparse(u).hostname for s in srcs.values() for u in s['index'] + [s['item']]}

class RedirectGuard(urllib.request.HTTPRedirectHandler):
    """Redirects must stay on https and on the allowlist, like the first URL."""
    def __init__(self, hosts): self.hosts = hosts
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urllib.parse.urlparse(newurl)
        if u.scheme != 'https' or u.hostname not in self.hosts: raise SystemExit(f'refused redirect to {newurl}')
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(url, srcs, cap=ITEM_CAP):
    u = urllib.parse.urlparse(url); hosts = allowed_hosts(srcs)
    if u.scheme != 'https' or u.hostname not in hosts:
        raise SystemExit(f'refused {url}: only https from hosts listed in references/sources.md')
    req = urllib.request.Request(url, headers={'User-Agent': 'design-lab/1', 'Accept': 'application/json, text/plain, */*'})
    for attempt in (1, 2, 3):  # retry dropped connections (flaky TLS); HTTP errors are answers, not retried
        try:
            with urllib.request.build_opener(RedirectGuard(hosts)).open(req, timeout=20) as r: data = r.read(cap + 1)
            break
        except urllib.error.HTTPError as e: raise SystemExit(f'{url}: HTTP {e.code}')
        except (urllib.error.URLError, OSError, __import__('http.client').client.HTTPException) as e:
            if attempt == 3: raise SystemExit(f'{url}: {getattr(e, "reason", None) or repr(e)}')
            __import__('time').sleep(attempt)
    if len(data) > cap: raise SystemExit(f'refused {url}: larger than {cap} bytes')
    return data

def resolve(target, srcs):
    """'key:name' or a full https URL -> (source key, url)."""
    if '://' in target and not target.startswith('https://'): raise SystemExit(f'refused {target}: https only')
    if target.startswith('https://'):  # must fit a source's item pattern, so the right licence is credited
        key = next((k for k, s in srcs.items() if re.fullmatch(re.escape(s['item']).replace(re.escape('{name}'), '.+'), target)), None)
        if not key: raise SystemExit(f'refused {target}: matches no item pattern in references/sources.md')
        return key, target
    key, _, name = target.partition(':')
    if key not in srcs or not name: raise SystemExit(f'use <source>:<name> or an https URL; sources: {", ".join(srcs)}')
    return key, srcs[key]['item'].replace('{name}', urllib.parse.quote(name, safe='/'))

def payload_files(url, raw, srcs):
    """Fetched bytes -> (files [(name, text)], meta). Handles shadcn-style registry items and plain files."""
    try: d = json.loads(raw)
    except ValueError: d = None
    if isinstance(d, dict) and isinstance(d.get('files'), list):
        files = [(str(f.get('path') or f.get('target') or 'file'), f['content']) for f in d['files']
                 if isinstance(f, dict) and isinstance(f.get('content'), str)]
        return files, {k: d.get(k) for k in ('name', 'title', 'description', 'dependencies', 'devDependencies', 'registryDependencies')}
    path = urllib.parse.unquote(urllib.parse.urlparse(url).path)
    return [(path, raw.decode('utf-8', 'replace'))], {'name': os.path.splitext(os.path.basename(path))[0]}

def slugify(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:60] or 'primitive'

def save_primitive(lib, key, url, raw, srcs, slug=None):
    files, meta = payload_files(url, raw, srcs)
    if not files: raise SystemExit(f'{url}: no files in the response')
    src = srcs[key]; slug = slugify(slug or f"{key}-{meta.get('name') or 'item'}")
    P = os.path.join(lib, 'primitives', slug); S = os.path.join(P, 'src')
    old = os.path.join(P, 'meta.json')
    if os.path.exists(old) and json.load(open(old)).get('url') != url:
        raise SystemExit(f'{slug} already holds {json.load(open(old)).get("url")}; give another slug')
    __import__('shutil').rmtree(S, ignore_errors=True); os.makedirs(S)  # a re-add replaces the code, never the card
    written = []
    for path, text in files:
        name = os.path.basename(path.rstrip('/'))  # basename only: registry paths never escape src/
        if name in ('', '.', '..'): name = 'file'
        while name in written: name = '_' + name
        open(os.path.join(S, name), 'w').write(text); written.append(name)
    deps = sorted(set((meta.get('dependencies') or []) + (meta.get('registryDependencies') or [])))
    meta.update({'source': key, 'url': url, 'licence': src['licence'], 'stack': src['stack'], 'files': written,
                 'fetchedAt': __import__('datetime').date.today().isoformat(), 'sha256': __import__('hashlib').sha256(raw).hexdigest()})
    json.dump(meta, open(os.path.join(P, 'meta.json'), 'w'), ensure_ascii=False, indent=1)
    card = os.path.join(P, 'card.md')
    if not os.path.exists(card):  # never overwrite the analysis; a re-add only refreshes src/ and meta.json
        t = open(os.path.join(SKILL_DIR, 'references', 'primitive-card.md')).read()
        desc = f"{meta['description']} (registry's words, unverified: rewrite after vetting)" if meta.get('description') else 'TODO'
        for k, v in {'title': meta.get('title') or meta.get('name') or slug, 'description': desc,
                     'source': src['name'], 'url': url, 'date': meta['fetchedAt'], 'licence': src['licence'], 'stack': src['stack'],
                     'deps': ', '.join(deps) or 'none', 'files': ', '.join(written)}.items():
            t = t.replace('{{' + k + '}}', str(v))
        open(card, 'w').write(t)
    prim_index(lib)
    return P

def prim_add(lib, target, slug=None):
    if not target: raise SystemExit('usage: design prim add <source>:<name> | <https-url> [slug]')
    srcs = load_sources(); key, url = resolve(target, srcs)
    P = save_primitive(lib, key, url, fetch(url, srcs), srcs, slug)
    print(f'saved -> {P}\n  card.md (fill the TODOs and run the quality gate)  meta.json  src/: {", ".join(sorted(os.listdir(os.path.join(P, "src"))))}')

def prims(lib):
    return sorted(d for d in glob.glob(os.path.join(lib, 'primitives', '*')) if os.path.isfile(os.path.join(d, 'card.md')))

def prim_index(lib):
    out = []
    for d in prims(lib):
        card = open(os.path.join(d, 'card.md')).read(); meta = json.load(open(os.path.join(d, 'meta.json'))) if os.path.exists(os.path.join(d, 'meta.json')) else {}
        st = re.search(r'^status:\s*(\S+)', card, re.M); ty = re.search(r'\*\*Type:\*\*\s*(.+)', card)
        out.append({'slug': os.path.basename(d), 'source': meta.get('source'), 'url': meta.get('url'), 'status': st.group(1) if st else '?',
                    'type': ty.group(1).strip()[:40] if ty else '', 'tags': tags_of_text(card), 'files': meta.get('files', [])})
    os.makedirs(os.path.join(lib, 'primitives'), exist_ok=True)
    json.dump(out, open(os.path.join(lib, 'primitives', 'index.json'), 'w'), ensure_ascii=False, indent=1)
    return out

def prim_list(lib):
    rows = prim_index(lib)
    for p in rows: print(f"{p['slug']:<34} {p['status']:<9} {str(p['source']):<16} {p['type'][:28]:<28} {' '.join('#' + t for t in p['tags'])[:60]}")
    if not rows: print('no primitives yet: design prim find <words> --online, then design prim add <source>:<name>')

def index_items(data):
    """A cached index (registry JSON or GitHub dir listing) -> [{name, text}] to search."""
    if isinstance(data, dict): data = data.get('items', [])
    out = []
    for i in data if isinstance(data, list) else []:
        if not isinstance(i, dict) or i.get('type') == 'dir': continue
        name = i.get('path') or i.get('name') or ''
        out.append({'name': name, 'text': ' '.join(str(i.get(k) or '') for k in ('name', 'path', 'title', 'description', 'type')) + ' ' + ' '.join(i.get('categories') or [])})
    return out

def prim_find(lib, words, stack=None, online=False, refresh=False):
    words = [w.lower().lstrip('#') for w in words]; srcs = load_sources(); C = os.path.join(lib, 'primitives', '_cache')
    score = lambda t: sum(t.lower().count(w) for w in words)
    local = sorted(((score(open(os.path.join(d, 'card.md')).read()), os.path.basename(d)) for d in prims(lib)), reverse=True)
    print('== in your library'); [print(f'  {s}  design prim show {slug}') for s, slug in local if s] or print('  nothing')
    saved = {}  # url -> (slug, status): saved ones are marked, rejected ones are not offered again
    for d in prims(lib):
        m = os.path.join(d, 'meta.json'); st = re.search(r'^status:\s*(\S+)', open(os.path.join(d, 'card.md')).read(), re.M)
        if os.path.exists(m): saved[json.load(open(m)).get('url')] = (os.path.basename(d), st.group(1) if st else '?')
    hits = []
    for key, src in srcs.items():
        cache = os.path.join(C, key + '.json')
        if online and (refresh or not os.path.exists(cache)) and src['index']:
            merged, failed = [], 0
            for u in src['index']:  # keep what loaded: a flaky part must not force a full re-fetch every run
                try: merged += index_items(json.loads(fetch(u, srcs, INDEX_CAP)))
                except (SystemExit, ValueError) as e: failed += 1; print(f'  ! {key}: {e}')
            if merged and not (failed and os.path.exists(cache)):
                os.makedirs(C, exist_ok=True); json.dump(merged, open(cache, 'w'), ensure_ascii=False)
            if failed: print(f'  ! {key}: {failed} of {len(src["index"])} index part(s) failed' + ('; cached the rest, --refresh retries' if merged else ''))
        if not os.path.exists(cache): continue
        vanilla_src = src['vanilla'].lower().startswith('yes')
        for it in json.load(open(cache)):
            if stack == 'html' and not (vanilla_src or it['name'].endswith(('-JS-CSS', '-vanilla'))): continue
            if stack == 'react' and vanilla_src: continue
            s = score(it['text'])
            mine = saved.get(resolve(f"{key}:{it['name']}", srcs)[1]) if s else None
            if s and not (mine and mine[1].startswith('rejected')): hits.append((s, key, it['name'], f'   (saved as {mine[0]}, {mine[1]})' if mine else ''))
    print('== in source indexes' + ('' if online else ' (cached only; add --online to fetch missing indexes)'))
    for s, key, name, note in sorted(hits, key=lambda h: (-h[0], h[1], h[2]))[:25]: print(f'  {s}  design prim add {key}:{name}{note}')
    if not hits: print('  nothing' + ('' if online else '; try --online') + '. Then search the web for the effect (sources.md lists more)')

def prim_find_cli(a):
    rest, words, stack, i = a[1:], [], None, 0
    while i < len(rest):
        if rest[i] == '--stack' and i + 1 < len(rest): stack = rest[i + 1]; i += 2; continue
        if rest[i].startswith('--') and rest[i] not in ('--online', '--refresh'): raise SystemExit(f'unknown flag {rest[i]} (--stack html|react, --online, --refresh)')
        if not rest[i].startswith('--'): words.append(rest[i])
        i += 1
    if stack not in (None, 'html', 'react'): raise SystemExit('--stack takes html or react')
    if not words: raise SystemExit('give words to search for, e.g. design prim find marquee logos --online')
    prim_find(a[0], words, stack, '--online' in rest, '--refresh' in rest)

TOKEN_DEF = re.compile(r'^\s*(?:--[\w-]+\s*:|@media|@container)')  # definitions, and queries (CSS forbids var() there)
LITERALS = re.compile(r'#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\((?!\s*var\()[^)]*\)|cubic-bezier\([^)]*\)'
                      r'|(?<![\w.#])(?!0(?:px|rem|em)\b)(?!1px\b)\d*\.?\d+(?:px|rem|em)\b|(?<![\w.-])(?!0m?s\b)\d*\.?\d+m?s\b'
                      r'|\b(?:bg|text|border|from|to|via|fill|stroke|ring|shadow)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d{2,3}\b')

def lint_tokens(path):
    """Literals (colours, sizes, easings, durations, Tailwind palette classes) that bypass tokens.css. Token definitions are skipped.
    shortcut: unitless JS numbers (duration: 300) are not caught; read those by eye."""
    hits = []
    for n, line in enumerate(open(path, errors='replace'), 1):
        pos = 0
        for seg in re.split(r'(?<=[;{}])', line):  # judge each declaration, so minified CSS works too
            if not TOKEN_DEF.match(seg): hits += [(n, pos + m.start() + 1, m.group(0)) for m in LITERALS.finditer(seg)]
            pos += len(seg)
    return hits

def prim_lint(paths):
    total = 0
    if not paths or not all(os.path.isfile(p) for p in paths): raise SystemExit('prim lint needs existing files: ' + ' '.join(p for p in paths if not os.path.isfile(p)))
    for p in paths:
        for n, c, lit in lint_tokens(p): print(f'{p}:{n}:{c}  {lit}'); total += 1
    print(f'{total} literal(s) not using tokens' if total else 'clean: every colour, size and easing reads a token')
    return 1 if total else 0

def tags_of_text(text): return sorted(set(re.findall(r'(?<![\w&])#([a-z][\w-]+)', re.sub(r'<!--.*?-->', '', text, flags=re.S))))

SCRUB_KEYS = {'text', 'sample', 'heading', 'title', 'description', 'src'}
MEDIA_RE = re.compile(r'url\([^)]*(?:\)|$)|data:[a-z]+/[^\s"\')]+|https?://[^\s"\',)]+\.(?:jpe?g|png|gif|webp|avif|svg|bmp|tiff?|heic|mp4|webm|mov|m3u8)\b[^\s"\',)]*', re.I)

def scrub_value(v, key=None):
    if isinstance(v, dict): return {k: scrub_value(x, k) for k, x in v.items()}
    if isinstance(v, list): return [scrub_value(x) for x in v]
    if isinstance(v, str): return '' if key in SCRUB_KEYS else MEDIA_RE.sub('[media removed]', v)
    return v

def scrub(site):
    """Structure-only captures: drop page text and every media reference before anyone reads the files."""
    for name in ('record.json', 'samples.json'):
        path = os.path.join(site, name)
        data = scrub_value(json.load(open(path)))
        with open(path, 'w') as f: json.dump(data, f, ensure_ascii=False)

def selftest():
    assert scrub_value('src: url(https://x/cut') == 'src: [media removed]'  # probe truncates long rules
    dirty = {'title': 'Art', 'bg':'url("https://x/a.jpg") no-repeat', 'videos': [{'src': 'https://x/v.mp4'}], 'var': 'data:image/png;base64,AAAA', 'link': 'https://x/b.webp?w=1', 'size': 12}
    assert scrub_value(dirty) == {'title': '', 'bg': '[media removed] no-repeat', 'videos': [{'src': ''}], 'var': '[media removed]', 'link': '[media removed]', 'size': 12}, scrub_value(dirty)
    xs = [i / 10 for i in range(11)]
    assert fit_curve(xs, [1 - (1 - x) ** 2 for x in xs])[0].startswith('power1.out')
    assert fit_curve(xs, xs)[0] == 'linear'
    assert matrix('matrix(0.6, 0, 0, 0.6, 0, 0)')[0] == 0.6 and matrix('none') == (1.0, 1.0, 0.0, 0.0, 0.0)
    el = lambda top, pos='relative': {'rect': [0, top, 10, 10], 'position': pos}
    samples = [{'y': y, 'els': [el(0 if 100 <= y <= 500 else 100 - y)]} for y in range(0, 700, 50)]
    assert pinned_ranges(samples, 0) and pinned_ranges(samples, 0)[0][:2] == (100, 500), pinned_ranges(samples, 0)
    # primitives: sources table, allowlist, registry parsing, card, search, lint (all offline)
    import tempfile, io, contextlib
    srcs = load_sources()
    assert '---' not in srcs and {'reactbits', 'magicui', 'uiverse'} <= set(srcs) and srcs['uiverse']['index'] and '{name}' in srcs['reactbits']['item'], srcs.keys()
    assert resolve('reactbits:Aurora-JS-CSS', srcs) == ('reactbits', 'https://reactbits.dev/r/Aurora-JS-CSS.json')
    for bad in ('http://reactbits.dev/r/x.json', 'https://evil.example/x.json', 'file:///etc/passwd'):
        try: fetch(bad, srcs); raise AssertionError('allowed ' + bad)
        except SystemExit: pass
    item = json.dumps({'name': 'aurora', 'title': 'Aurora', 'description': 'Flowing aurora #background', 'dependencies': ['ogl'],
                       'files': [{'path': 'src/Aurora/Aurora.jsx', 'content': 'export default 1'}, {'path': '../../evil/Aurora.css', 'content': '.a{}'}]}).encode()
    with tempfile.TemporaryDirectory() as lib:
        P = save_primitive(lib, 'reactbits', 'https://reactbits.dev/r/Aurora-JS-CSS.json', item, srcs)
        assert sorted(os.listdir(os.path.join(P, 'src'))) == ['Aurora.css', 'Aurora.jsx'], os.listdir(os.path.join(P, 'src'))
        meta = json.load(open(os.path.join(P, 'meta.json'))); card = open(os.path.join(P, 'card.md')).read()
        assert meta['dependencies'] == ['ogl'] and 'MIT' in meta['licence'] and 'Flowing aurora' in card and '{{' not in card
        open(os.path.join(P, 'card.md'), 'w').write(card.replace('status: TODO', 'status: vetted'))
        save_primitive(lib, 'reactbits', 'https://reactbits.dev/r/Aurora-JS-CSS.json', item, srcs)  # re-add keeps the analysis
        assert 'status: vetted' in open(os.path.join(P, 'card.md')).read() and prim_index(lib)[0]['status'] == 'vetted'
        out = io.StringIO()
        with contextlib.redirect_stdout(out): search(lib, ['aurora'])
        assert 'primitive reactbits-aurora' in out.getvalue(), out.getvalue()
        out = io.StringIO()
        with contextlib.redirect_stdout(out): search(lib, ['tabular'])
        assert 'reference/craft.md' in out.getvalue() and '### Tabular numbers' in out.getvalue(), out.getvalue()
        out = io.StringIO()
        with contextlib.redirect_stdout(out): search(lib, ['lagSmoothing'])
        assert 'reference/motion-stack.md' in out.getvalue(), out.getvalue()
        out = io.StringIO()
        with contextlib.redirect_stdout(out): search(lib, ['tie-breaks'])
        assert 'reference/style-map.md' in out.getvalue(), out.getvalue()
        os.makedirs(os.path.join(lib, 'styles')); open(os.path.join(lib, 'styles', 'demo.md'), 'w').write('# demo\n\n## Colours\nzzcanary #0071e3\n')
        out = io.StringIO()
        with contextlib.redirect_stdout(out): search(lib, ['zzcanary'])
        assert 'style/demo.md' in out.getvalue(), out.getvalue()
        assert payload_files('https://raw.githubusercontent.com/uiverse-io/galaxy/main/Buttons/a%20b.html', b'<b>', srcs)[1]['name'] == 'a b'
        # review fixes: redirects, URL→source, bad registry entries, slug collision, rejected hidden, lint edge cases
        try: RedirectGuard(allowed_hosts(srcs)).redirect_request(None, None, 302, '', {}, 'https://evil.example/x'); raise AssertionError('redirect allowed')
        except SystemExit: pass
        assert resolve('https://raw.githubusercontent.com/uiverse-io/galaxy/main/Buttons/x.html', srcs)[0] == 'uiverse'
        assert resolve('gltransitions:transitions/BookFlip.glsl', srcs) == ('gltransitions', 'https://raw.githubusercontent.com/gl-transitions/gl-transitions/master/transitions/BookFlip.glsl')
        assert resolve('https://canvasui.dev/r/liquid-vanilla.json', srcs)[0] == 'canvasui'
        assert resolve('vanta:dist/vanta.fog.min.js', srcs)[1] == 'https://raw.githubusercontent.com/tengbao/vanta/master/dist/vanta.fog.min.js'
        assert resolve('liquidglass:container.js', srcs)[1] == 'https://raw.githubusercontent.com/dashersw/liquid-glass-js/main/container.js'
        for bad in ('https://raw.githubusercontent.com/attacker/repo/main/x.html', 'https://api.github.com/repos/uiverse-io/galaxy/contents/Buttons'):
            try: resolve(bad, srcs); raise AssertionError('resolved ' + bad)
            except SystemExit: pass
        weird = json.dumps({'name': 'w', 'files': [{'path': '..', 'content': 'a'}, {'path': 'x.js', 'content': 5}, {'path': 'ok.js', 'content': 'b'}]}).encode()
        W = save_primitive(lib, 'magicui', 'https://magicui.design/r/w.json', weird, srcs)
        assert sorted(os.listdir(os.path.join(W, 'src'))) == ['file', 'ok.js'], os.listdir(os.path.join(W, 'src'))
        try: save_primitive(lib, 'magicui', 'https://magicui.design/r/other.json', weird, srcs, slug='magicui-w'); raise AssertionError('slug clobbered')
        except SystemExit: pass
        c = open(os.path.join(W, 'card.md')).read().replace('status: TODO', 'status: rejected:'); open(os.path.join(W, 'card.md'), 'w').write(c)
        os.makedirs(os.path.join(lib, 'primitives', '_cache')); json.dump([{'name': 'w', 'text': 'w wobble'}, {'name': 'v', 'text': 'v wobble'}], open(os.path.join(lib, 'primitives', '_cache', 'magicui.json'), 'w'))
        out = io.StringIO()
        with contextlib.redirect_stdout(out): prim_find(lib, ['wobble'])
        assert 'magicui:v' in out.getvalue() and 'magicui:w' not in out.getvalue(), out.getvalue()
        css2 = os.path.join(lib, 'm.css')
        open(css2, 'w').write('.a{color:hsl(var(--primary));background:rgb(var(--c) / .5)}\n:root{--a:#fff}.b{color:#000}\n  --x: 1px; color:#123456;\n')
        assert [l for _, _, l in lint_tokens(css2)] == ['#000', '#123456'], lint_tokens(css2)
        open(css2, 'w').write('.s{transition:visibility 0s var(--dur-base),opacity 0ms;animation:a .3s 0.5s}\n')
        assert [l for _, _, l in lint_tokens(css2)] == ['.3s', '0.5s'], lint_tokens(css2)  # zero durations are not design values
        assert index_items({'items': [{'name': 'marquee', 'description': 'scrolling row'}]})[0]['name'] == 'marquee'
        assert index_items([{'name': 'Buttons', 'type': 'dir'}, {'name': 'a.html', 'path': 'Cards/a.html', 'type': 'file'}]) == [{'name': 'Cards/a.html', 'text': 'a.html Cards/a.html   file '}]
        css = os.path.join(lib, 't.css')
        open(css, 'w').write(':root{\n  --c: #ff0000;\n}\n.a{color:#ff0000;margin:13px;padding:0px;border:1px solid var(--c);transition:opacity .3s cubic-bezier(.2,1,.3,1)}\n'
                             '.b{color:var(--color-ink);margin:var(--space-16)}\n<div class="bg-blue-500 text-[13px]">')
        lits = [l for _, _, l in lint_tokens(css)]
        assert lits == ['#ff0000', '13px', '.3s', 'cubic-bezier(.2,1,.3,1)', 'bg-blue-500', '13px'], lits
    print('selftest ok')

if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['help']
    {'scrub': lambda: scrub(a[0]), 'motion': lambda: motion(a[0]), 'summary': lambda: summary(a[0]), 'index': lambda: print(len(index(a[0])), 'sites indexed'), 'list': lambda: list_(a[0]),
     'search': lambda: search(a[0], a[1:]), 'mix': lambda: mix(a[0], a[1:]), 'selftest': selftest,
     'prim-find': lambda: prim_find_cli(a),
     'prim-add': lambda: prim_add(a[0], a[1] if len(a) > 1 else None, a[2] if len(a) > 2 else None), 'prim-list': lambda: prim_list(a[0]),
     'prim-lint': lambda: sys.exit(prim_lint(a))}.get(cmd, lambda: print(__doc__))()
