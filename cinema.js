(() => {
  const reel = document.querySelector('.reel');
  if (!reel || !window.gsap || !window.ScrollTrigger) return; // fallback: native scroll-snap row
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  gsap.registerPlugin(ScrollTrigger);
  // Mobile address bar showing/hiding must not re-measure the pin mid-scroll
  ScrollTrigger.config({ ignoreMobileResize: true });
  const root = document.documentElement;
  const header = document.querySelector('.site-header');
  const headerOffset = () => -(header ? header.offsetHeight : 72) - 16;

  // Smooth inertial scrolling
  let lenis = null;
  if (window.Lenis) {
    lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.9 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(time => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);

    document.addEventListener('click', event => {
      const link = event.target.closest('a[href^="#"]');
      if (!link || link.classList.contains('skip-link')) return;
      const id = link.getAttribute('href');
      const target = id === '#top' ? 0 : document.querySelector(id);
      if (target === null) return;
      event.preventDefault();
      lenis.scrollTo(target, { offset: target === 0 ? 0 : headerOffset(), duration: 1.4 });
      history.pushState(null, '', id);
    });
  }

  const stage = reel.querySelector('.reel-stage');
  const track = reel.querySelector('.reel-track');
  const scenes = [...track.querySelectorAll('.scene')];
  const frames = scenes.map(s => s.querySelector('.scene-frame'));
  const images = scenes.map(s => s.querySelector('.scene-frame img'));
  root.classList.add('cine-ready');

  // Ambient light layer + HUD
  const ambient = stage.querySelector('.reel-ambient');
  const glows = images.map(img => {
    if (!img || !ambient) return null;
    const glow = new Image();
    glow.alt = ''; glow.decoding = 'async'; glow.loading = 'lazy';
    glow.src = img.getAttribute('src');
    ambient.appendChild(glow);
    return glow;
  });
  const count = stage.querySelector('.reel-count b');
  const bar = stage.querySelector('.reel-progress i');
  let lastActive = -1;
  let tween = null;
  track.scrollLeft = 0;

  const distance = () => Math.max(0, track.scrollWidth - window.innerWidth);
  const clamp = (v, min, max) => Math.min(max, Math.max(min, v));

  function updateFocus() {
    const vw = window.innerWidth;
    const centre = vw / 2;
    const gap = parseFloat(getComputedStyle(track).columnGap) || 0;
    let activeIndex = 0, best = Infinity;
    frames.forEach((frame, i) => {
      const rect = scenes[i].getBoundingClientRect();
      const offset = (rect.left + rect.width / 2 - centre) / (rect.width + gap);
      const t = clamp(Math.abs(offset), 0, 1);           // 0 = centred, 1 = one slot away
      gsap.set(frame, { scale: 1.03 - 0.11 * t, opacity: 1 - 0.5 * t });
      if (images[i]) gsap.set(images[i], { xPercent: clamp(offset, -1, 1) * -3.6 }); // inner camera pan
      if (Math.abs(offset) < best) { best = Math.abs(offset); activeIndex = i; }
    });
    scenes.forEach((s, i) => s.classList.toggle('is-active', i === activeIndex && best < 0.35));
    if (activeIndex !== lastActive) {
      lastActive = activeIndex;
      glows.forEach((g, i) => g && g.classList.toggle('is-on', i === activeIndex));
      if (count) count.textContent = String(activeIndex + 1).padStart(2, '0');
    }
    if (bar && tween) bar.style.transform = `scaleX(${tween.progress()})`;
  }

  tween = gsap.to(track, {
    x: () => -distance(),
    ease: 'none',
    onUpdate: updateFocus, // fires on every scrub tick, not only on scroll
    scrollTrigger: {
      trigger: stage,
      start: 'top top',
      end: () => '+=' + distance() * 1.15,
      pin: true,
      scrub: 1,
      anticipatePin: 1,
      invalidateOnRefresh: true,
      onRefresh: updateFocus,
      onToggle: self => root.classList.toggle('reel-immersive', self.isActive)
    }
  });

  // Keyboard users tabbing into an off-screen scene: scroll the page so it becomes centred
  scenes.forEach((scene, i) => {
    scene.addEventListener('focusin', () => {
      stage.scrollLeft = 0; track.scrollLeft = 0; // undo the browser's own scroll-into-view
      requestAnimationFrame(() => {
        const st = tween.scrollTrigger;
        const y = st.start + 2 + (st.end - st.start - 4) * (scenes.length > 1 ? i / (scenes.length - 1) : 0);
        if (lenis) lenis.scrollTo(y, { immediate: true }); else window.scrollTo(0, y);
      });
    });
  });

  stage.addEventListener('scroll', () => { stage.scrollLeft = 0; });
  updateFocus();
  window.addEventListener('load', () => ScrollTrigger.refresh());
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => ScrollTrigger.refresh());
})();
