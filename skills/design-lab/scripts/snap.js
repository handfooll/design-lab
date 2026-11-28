// design-lab / snap.js — one motion sample at the current scroll position. The first call picks what to track
// (anything already transformed, faded, clipped, sticky/fixed, large media, headings and buttons in the first screens);
// later calls return the same elements, so samples can be diffed scroll step by scroll step.
(() => {
  const vh = innerHeight;
  if (!window.__dlTrack) {
    const all = [...document.querySelectorAll('body *')].slice(0, 6000);
    const pick = all.filter(e => {
      const s = getComputedStyle(e), r = e.getBoundingClientRect(), top = r.top + scrollY;
      if (r.width < 4 || r.height < 4) return false;
      if (s.transform !== 'none' || s.opacity !== '1' || s.clipPath !== 'none' || /sticky|fixed/.test(s.position)) return true;
      if (/^(IMG|VIDEO|MUX-PLAYER|PICTURE|CANVAS)$/.test(e.tagName) && r.width * r.height > innerWidth * vh * .08) return true;
      if (/^(H1|H2|HEADER)$/.test(e.tagName) && top < vh * 6) return true;
      return false;
    }).slice(0, 220);
    const inFixed = (e) => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) if (getComputedStyle(a).position === 'fixed') return true; return false; };
    window.__dlFixed = pick.map(inFixed);
    window.__dlTrack = pick;
    pick.forEach((e, i) => e.setAttribute('data-dl', i));
  }
  const name = (e) => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 3).join('.') : '')).slice(0, 80);
  return JSON.stringify({ y: Math.round(scrollY), vh, vw: innerWidth, els: window.__dlTrack.map((e, i) => {
    const s = getComputedStyle(e), r = e.getBoundingClientRect();
    return { i, name: name(e), text: (e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 40),
      rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)],
      transform: s.transform, opacity: s.opacity, clip: s.clipPath, radius: s.borderRadius, bg: s.backgroundColor, color: s.color,
      filter: s.filter, position: s.position, visibility: s.visibility, inFixed: window.__dlFixed[i] };
  }) });
})()
