// design-lab / probe.js — runs inside the page (Safari "do JavaScript"), returns one JSON string:
// the site's design tokens, type, colour, layout, sections, components and motion setup, measured from the live DOM.
(() => {
  const vw = innerWidth, vh = innerHeight;
  const els = [...document.querySelectorAll('body *')].filter(e => !/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|LINK|META|svg|path|g|defs)$/i.test(e.tagName)).slice(0, 4000);
  const count = (arr) => Object.entries(arr.reduce((m, v) => (v && (m[v] = (m[v] || 0) + 1), m), {})).sort((a, b) => b[1] - a[1]);
  const short = (e) => e ? (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 3).join('.') : '')).slice(0, 90) : null;
  const text = (e, n = 80) => (e?.innerText || '').replace(/\s+/g, ' ').trim().slice(0, n);
  const visible = (e) => { const r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
  const cs = new Map(els.map(e => [e, getComputedStyle(e)]));
  const S = (e) => cs.get(e) || getComputedStyle(e);
  const vis = els.filter(visible);
  const pickStyle = (e, keys) => Object.fromEntries(keys.map(k => [k, S(e).getPropertyValue(k)]).filter(([, v]) => v && !['none', 'normal', 'auto', '0px', 'rgba(0, 0, 0, 0)'].includes(v)));
  const TYPE = ['font-family', 'font-size', 'font-weight', 'font-style', 'line-height', 'letter-spacing', 'text-transform', 'color'];
  const BOX = ['background-color', 'color', 'border', 'border-radius', 'padding', 'box-shadow', 'transition', 'font-family', 'font-size', 'font-weight', 'letter-spacing', 'text-transform'];

  // colour: weighted by painted area for backgrounds, by element count for text
  const bgArea = {}, fg = [];
  for (const e of vis) {
    const s = S(e), r = e.getBoundingClientRect();
    if (s.backgroundColor !== 'rgba(0, 0, 0, 0)') bgArea[s.backgroundColor] = (bgArea[s.backgroundColor] || 0) + Math.round(r.width * r.height / 1000);
    if (e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) fg.push(s.color);
  }
  // fonts
  const faces = [...(document.fonts || [])].map(f => `${f.family.replace(/"/g, '')} ${f.weight} ${f.style}${f.status === 'loaded' ? '' : ' (' + f.status + ')'}`);
  const roleType = {};
  for (const sel of ['h1', 'h2', 'h3', 'h4', 'p', 'a', 'button', 'nav a', 'li', 'small', 'blockquote', 'figcaption', 'label', 'input']) {
    const e = document.querySelector(sel); if (e && visible(e)) roleType[sel] = { sample: text(e, 50), ...pickStyle(e, TYPE) };
  }
  const textEls = vis.filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1));
  // stylesheet walk: keyframes, :root variables, media queries, @font-face sources (cross-origin sheets are skipped)
  const keyframes = {}, vars = {}, media = new Set(), fontSrc = []; let blockedSheets = 0;
  const walk = (rules) => { for (const r of rules) {
    if (r.type === 7) keyframes[r.name] = r.cssText.replace(/\s+/g, ' ').slice(0, 400);
    else if (r.type === 4) { media.add(r.conditionText || r.media.mediaText); walk(r.cssRules); }
    else if (r.type === 5) fontSrc.push(r.cssText.replace(/\s+/g, ' ').slice(0, 220));
    else if (r.type === 1 && /^(:root|html)$/.test(r.selectorText)) for (const p of r.style) if (p.startsWith('--')) vars[p] = r.style.getPropertyValue(p).trim();
    else if (r.cssRules) walk(r.cssRules);
  } };
  for (const sh of document.styleSheets) { try { walk(sh.cssRules); } catch { blockedSheets++; } }
  const usedAnims = count(vis.map(e => S(e).animationName).filter(n => n && n !== 'none'));
  // layout
  const containers = count(vis.filter(e => { const s = S(e); return s.maxWidth !== 'none' && s.marginLeft === s.marginRight && parseFloat(s.maxWidth) > 600; }).map(e => S(e).maxWidth));
  const notConsent = (e) => !e.closest('[class*="osano" i],[class*="cookie" i],[id*="cookie" i],[class*="consent" i],[id*="onetrust" i],[class*="cky" i]');
  const header = [...document.querySelectorAll('header, [class*="nav_bar" i], [class*="navbar" i], [class*="header" i], nav')].find(e => notConsent(e) && visible(e) && e.getBoundingClientRect().top < 40) || null;
  const pageLayers = ['html', 'body'].flatMap(t => ['::before', '::after', ''].map(ps => { const el = document.querySelector(t), z = getComputedStyle(el, ps || null);
    return (z.backgroundImage !== 'none' || (ps && z.content !== 'none' && z.backgroundColor !== 'rgba(0, 0, 0, 0)')) ? { layer: t + ps, position: z.position, background: z.backgroundImage !== 'none' ? z.backgroundImage : z.backgroundColor, attachment: z.backgroundAttachment } : null; })).filter(Boolean);
  const sticky = vis.filter(e => /sticky|fixed/.test(S(e).position) && notConsent(e)).slice(0, 25).map(e => ({ el: short(e), position: S(e).position, top: S(e).top, size: [Math.round(e.offsetWidth), Math.round(e.offsetHeight)], z: S(e).zIndex }));
  // sections, top to bottom
  const root = document.querySelector('main') || document.body;
  let blocks = [...root.children].filter(e => e.offsetHeight > 120);
  if (blocks.length < 3) blocks = [...root.querySelectorAll(':scope > * > *')].filter(e => e.offsetHeight > 120);
  const sections = blocks.slice(0, 40).map(e => { const h = e.querySelector('h1,h2,h3'); const r = e.getBoundingClientRect(); return {
    el: short(e), top: Math.round(r.top + scrollY), height: Math.round(r.height), heightVh: +(r.height / vh).toFixed(2), heading: text(h, 70), text: text(e, 120),
    bg: S(e).backgroundColor, images: e.querySelectorAll('img,picture').length, videos: e.querySelectorAll('video,mux-player').length,
    sticky: [...e.querySelectorAll('*')].filter(c => S(c).position === 'sticky').length, links: e.querySelectorAll('a').length }; });
  // components
  const ctas = [...document.querySelectorAll('a[class*="btn" i], a[class*="button" i], a[class*="cta" i], button')].filter(visible).slice(0, 8).map(e => ({ el: short(e), text: text(e, 30), ...pickStyle(e, BOX) }));
  const imgs = vis.filter(e => e.tagName === 'IMG');
  const imgTreat = count(imgs.map(e => [S(e).objectFit, S(e).borderRadius, S(e).filter !== 'none' ? S(e).filter : ''].join(' | ')));
  // empty boxes where media sits: geometry only, never a source
  const slots = vis.filter(e => /^(IMG|VIDEO|MUX-PLAYER|CANVAS)$/.test(e.tagName) || S(e).backgroundImage.includes('url(')).slice(0, 200).map(e => { const r = e.getBoundingClientRect(); return { el: short(e), rect: [Math.round(r.left), Math.round(r.top + scrollY), Math.round(r.width), Math.round(r.height)], fit: S(e).objectFit, radius: S(e).borderRadius }; });
  const videos = [...document.querySelectorAll('video, mux-player')].slice(0, 10).map(v => ({ el: short(v), autoplay: v.autoplay ?? v.getAttribute('autoplay'), loop: v.loop ?? v.hasAttribute('loop'), muted: v.muted, src: (v.currentSrc || v.getAttribute('src') || v.getAttribute('playback-id') || '').slice(0, 120), size: [v.offsetWidth, v.offsetHeight] }));
  // motion setup: libraries exposed globally + script URLs that name them
  const scripts = [...document.scripts].map(s => s.src).filter(Boolean);
  const named = (re) => scripts.filter(s => re.test(s)).slice(0, 3);
  const st = window.ScrollTrigger?.getAll?.().slice(0, 40).map(t => ({ trigger: short(t.trigger), start: t.start, end: t.end, scrub: t.vars?.scrub ?? null, pin: !!t.vars?.pin, toggle: t.vars?.toggleActions || null })) || null;
  const libs = {
    gsap: window.gsap?.version || (named(/gsap/i).length ? 'bundled' : null), scrollTrigger: st,
    lenis: !!(window.lenis || window.Lenis || document.documentElement.classList.contains('lenis')), locomotive: !!document.querySelector('[data-scroll-container]'),
    framer: !!document.querySelector('[data-framer-component-type],[data-framer-name]') || named(/framer/i).length > 0,
    swiper: !!document.querySelector('.swiper, swiper-container'), splide: !!document.querySelector('.splide'), lottie: !!document.querySelector('lottie-player, [class*="lottie" i]'),
    three: !!window.THREE || !!document.querySelector('canvas[data-engine], canvas.webgl'), canvas: document.querySelectorAll('canvas').length,
    aos: !!document.querySelector('[data-aos]'), intersectionReveals: vis.filter(e => S(e).opacity === '0').length,
    webflow: !!document.documentElement.dataset.wfPage, nextjs: !!window.__NEXT_DATA__ || !!document.querySelector('script[src*="/_next/"]'),
    tailwindish: vis.slice(0, 400).filter(e => typeof e.className === 'string' && /\b(md|lg):|\bflex\b|\bpx-\d/.test(e.className)).length > 40,
  };
  return JSON.stringify({
    url: location.href, title: document.title, description: document.querySelector('meta[name=description]')?.content || '', lang: document.documentElement.lang,
    viewport: [vw, vh], pageHeight: document.documentElement.scrollHeight, screens: +(document.documentElement.scrollHeight / vh).toFixed(1), measuredAt: new Date().toISOString(),
    colour: { backgroundsByArea: Object.entries(bgArea).sort((a, b) => b[1] - a[1]).slice(0, 12), text: count(fg).slice(0, 10), themeColor: document.querySelector('meta[name=theme-color]')?.content || null },
    type: { faces: [...new Set(faces)].slice(0, 30), familiesInUse: count(textEls.map(e => S(e).fontFamily.split(',')[0].replace(/"/g, ''))).slice(0, 6), sizes: count(textEls.map(e => S(e).fontSize)).slice(0, 16), letterSpacing: count(textEls.map(e => S(e).letterSpacing)).slice(0, 8), transforms: count(textEls.map(e => S(e).textTransform)).slice(0, 4), roles: roleType },
    shape: { radii: count(vis.map(e => S(e).borderRadius)).filter(([v]) => v !== '0px').slice(0, 8), shadows: count(vis.map(e => S(e).boxShadow)).filter(([v]) => v !== 'none').slice(0, 6), borders: count(vis.map(e => S(e).borderTopWidth + ' ' + S(e).borderTopStyle)).filter(([v]) => !/^0px|none/.test(v)).slice(0, 6) },
    motion: { libs, transitions: count(vis.map(e => S(e).transition).filter(t => t && !/^all 0s/.test(t))).slice(0, 14), animationsInUse: usedAnims.slice(0, 12), keyframes, timing: count(vis.flatMap(e => S(e).transitionTimingFunction.split(/,\s*(?![^()]*\))/))).slice(0, 8) },
    layout: { pageLayers, containers: containers.slice(0, 6), breakpoints: [...media].slice(0, 30), sticky, header: header ? { el: short(header), ...pickStyle(header, ['position', 'height', 'background-color', 'color', 'transition', 'border-bottom', 'box-shadow', 'backdrop-filter']) } : null },
    sections, components: { ctas, images: { count: imgs.length, treatments: imgTreat.slice(0, 6) }, videos, slots },
    tokens: { cssVariables: Object.fromEntries(Object.entries(vars).slice(0, 120)), fontFaceRules: fontSrc.slice(0, 12), blockedSheets },
  });
})()
