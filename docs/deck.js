// Replace <img class="inline-svg"> with the SVG markup so the Panno webfont applies.
// Falls back to the plain <img> if fetching fails (e.g. when opened via file://).
async function inlineSvgs() {
  await Promise.all([...document.querySelectorAll('img.inline-svg')].map(async img => {
    try {
      const res = await fetch(img.src);
      if (!res.ok) return;
      const svg = new DOMParser().parseFromString(await res.text(), 'image/svg+xml').documentElement;
      if (svg.nodeName !== 'svg') return;
      svg.setAttribute('class', img.className.replace('inline-svg', '').trim());
      img.replaceWith(svg);
    } catch (e) { /* keep the <img> */ }
  }));
}
// --- SMIL animations in inlined SVGs (class "animated") ---------------------
// Each inline <svg> has its own animation clock. Rewind and pause every animated SVG,
// then play only the ones on the current slide. Print view and reduced motion show
// the final frame instead (data-anim-end on the <svg>, in seconds).
const params = new URLSearchParams(location.search);
const staticView = params.get('view') === 'print' || params.has('print-pdf') ||
  window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function syncAnimations(current) {
  document.querySelectorAll('svg.animated').forEach(svg => {
    if (typeof svg.pauseAnimations !== 'function') return;
    svg.pauseAnimations();
    if (staticView) {
      svg.setCurrentTime(Number(svg.dataset.animEnd || 0));
      return;
    }
    svg.setCurrentTime(0);
    if (current && current.contains(svg)) svg.unpauseAnimations();
  });
}

document.addEventListener('click', event => {
  const svg = event.target.closest && event.target.closest('svg.animated');
  if (!svg || staticView) return;
  svg.setCurrentTime(0);
  svg.unpauseAnimations();
});

inlineSvgs().then(() => {
  if (window.Reveal && Reveal.isReady()) {
    Reveal.layout();
    syncAnimations(Reveal.getCurrentSlide());
  }
});

function updateChrome({ currentSlide: slide }) {
  // Corner logo: hidden on the title slide (it has its own) and on full-bleed iframe slides.
  const logo = document.querySelector('.slide-logo');
  const hideLogo = slide.classList.contains('ugent-title') || slide.classList.contains('no-pad');
  logo.style.display = hideLogo ? 'none' : 'block';
  logo.classList.toggle('on-dark', slide.classList.contains('bg-primary'));

  // URL banner: shown on slides that declare data-url (and optionally data-url-label).
  const banner = document.querySelector('.url-banner');
  const url = slide.dataset.url;
  banner.replaceChildren();
  if (url) {
    if (slide.dataset.urlLabel) {
      const label = document.createElement('span');
      label.className = 'url-label';
      label.textContent = slide.dataset.urlLabel;
      banner.append(label);
    }
    banner.append(url);
  }
  banner.hidden = !url;
}

Reveal.on('ready', updateChrome);
Reveal.on('slidechanged', updateChrome);
Reveal.on('ready', ({ currentSlide }) => syncAnimations(currentSlide));
Reveal.on('slidechanged', ({ currentSlide }) => syncAnimations(currentSlide));

// Keep one caption in sync with the top visible screenshot, including reverse navigation.
function updateStackCaption() {
  const slide = Reveal.getCurrentSlide();
  const caption = slide && slide.querySelector('.interface-caption');
  if (!caption) return;
  const cards = [...slide.querySelectorAll('.interface-card')]
    .filter(card => !card.classList.contains('fragment') || card.classList.contains('visible'));
  const topCard = cards.reduce((top, card) =>
    !top || Number(card.style.zIndex) > Number(top.style.zIndex) ? card : top, null);
  caption.textContent = topCard?.querySelector('img')?.alt || '';
}

['ready', 'slidechanged', 'fragmentshown', 'fragmenthidden'].forEach(event => {
  Reveal.on(event, updateStackCaption);
});

// Click anywhere on the screenshot stack to reveal the next project.
document.querySelectorAll('.interface-pile-slide').forEach(slide => {
  slide.addEventListener('click', event => {
    if (!event.target.closest('a, button')) Reveal.next();
  });
});

Reveal.initialize({
  hash: true,
  width: 1600,
  height: 900,
  margin: 0.08,
  controls: true,
  progress: true,
  slideNumber: 'c/t',
  pdfMaxPagesPerSlide: 1,
  pdfSeparateFragments: false,
  plugins: [RevealNotes]
});
