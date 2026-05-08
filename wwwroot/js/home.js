/* ============================================================
   NandiVision — Home Page Dynamic Effects
   ============================================================ */

'use strict';

/* ── Intersection Observer for scroll-reveal ── */
const revealObs = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add('revealed');
      revealObs.unobserve(e.target);
    }
  });
}, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));

/* ── Typed text effect in hero ── */
function typeWriter(el, words, speed = 80, pause = 2000) {
  let wi = 0, ci = 0, deleting = false;
  function tick() {
    const word = words[wi];
    el.textContent = deleting ? word.slice(0, ci--) : word.slice(0, ci++);
    if (!deleting && ci > word.length) { deleting = true; setTimeout(tick, pause); return; }
    if (deleting && ci < 0) { deleting = false; wi = (wi + 1) % words.length; ci = 0; }
    setTimeout(tick, deleting ? speed / 2 : speed);
  }
  tick();
}
const typedEl = document.getElementById('typed-breed');
if (typedEl) {
  typeWriter(typedEl, ['Holstein Friesian', 'Murrah Buffalo', 'Gir Cattle', 'Jersey Cow', 'Jaffarabadi', 'Sahiwal', 'Angus Cattle', 'Nili-Ravi'], 70, 1800);
}

/* ── Animated number counters (triggered on scroll) ── */
function animateNum(el) {
  const target = parseInt(el.dataset.target, 10);
  if (isNaN(target)) return;
  const dur = 2000, step = target / (dur / 16);
  let cur = 0;
  const t = setInterval(() => {
    cur = Math.min(cur + step, target);
    el.textContent = Math.floor(cur).toLocaleString() + (el.dataset.suffix || '');
    if (cur >= target) clearInterval(t);
  }, 16);
}
const numObs = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) { animateNum(e.target); numObs.unobserve(e.target); } });
}, { threshold: 0.5 });
document.querySelectorAll('.num-anim').forEach(el => numObs.observe(el));

/* ── Breed tab switching with animation ── */
window.showBreedTab = function(id, btn) {
  document.querySelectorAll('.breed-grid').forEach(g => {
    g.style.opacity = '0';
    g.style.transform = 'translateY(10px)';
    setTimeout(() => { g.style.display = 'none'; }, 200);
  });
  document.querySelectorAll('.breed-tab').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  setTimeout(() => {
    const grid = document.getElementById('breed-tab-' + id);
    grid.style.display = 'flex';
    requestAnimationFrame(() => {
      grid.style.opacity = '1';
      grid.style.transform = 'translateY(0)';
    });
  }, 220);
};

/* ── Tilt effect on feature cards ── */
document.querySelectorAll('.feature-card-3d').forEach(card => {
  card.addEventListener('mousemove', e => {
    const r = card.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5;
    const y = (e.clientY - r.top) / r.height - 0.5;
    card.style.transform = `perspective(600px) rotateY(${x * 10}deg) rotateX(${-y * 10}deg) translateY(-6px)`;
  });
  card.addEventListener('mouseleave', () => {
    card.style.transform = 'perspective(600px) rotateY(0) rotateX(0) translateY(0)';
  });
});

/* ── Parallax on hero section ── */
const heroSection = document.querySelector('.hero-section');
if (heroSection) {
  window.addEventListener('scroll', () => {
    const y = window.scrollY;
    heroSection.style.backgroundPositionY = `${y * 0.3}px`;
    const particles = heroSection.querySelector('.hero-particles');
    if (particles) particles.style.transform = `translateY(${y * 0.15}px)`;
  }, { passive: true });
}

/* ── Live breed search filter ── */
const searchInput = document.getElementById('breed-search');
if (searchInput) {
  searchInput.addEventListener('input', () => {
    const q = searchInput.value.toLowerCase().trim();
    document.querySelectorAll('.breed-chip').forEach(chip => {
      const name = chip.textContent.toLowerCase();
      chip.style.display = name.includes(q) ? '' : 'none';
      chip.style.opacity = name.includes(q) ? '1' : '0';
    });
    // Show all grids when searching
    if (q) {
      document.querySelectorAll('.breed-grid').forEach(g => {
        g.style.display = 'flex';
        g.style.opacity = '1';
        g.style.transform = 'none';
      });
    }
  });
}

/* ── Smooth scroll for anchor links ── */
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
});

/* ── Progress bar on scroll ── */
const progressBar = document.getElementById('scroll-progress');
if (progressBar) {
  window.addEventListener('scroll', () => {
    const pct = (window.scrollY / (document.body.scrollHeight - window.innerHeight)) * 100;
    progressBar.style.width = pct + '%';
  }, { passive: true });
}

/* ── Breed card flip on hover ── */
document.querySelectorAll('.breed-flip-card').forEach(card => {
  card.addEventListener('mouseenter', () => card.classList.add('flipped'));
  card.addEventListener('mouseleave', () => card.classList.remove('flipped'));
});

/* ── Stagger animation for breed chips ── */
function staggerChips(grid) {
  const chips = grid.querySelectorAll('.breed-chip');
  chips.forEach((chip, i) => {
    chip.style.animationDelay = `${i * 0.04}s`;
    chip.classList.add('chip-pop');
  });
}
document.querySelectorAll('.breed-grid').forEach(staggerChips);

/* ── Testimonial auto-scroll ── */
const testimonialTrack = document.getElementById('testimonial-track');
if (testimonialTrack) {
  let pos = 0;
  const speed = 0.4;
  function scrollTestimonials() {
    pos += speed;
    const maxScroll = testimonialTrack.scrollWidth / 2;
    if (pos >= maxScroll) pos = 0;
    testimonialTrack.style.transform = `translateX(-${pos}px)`;
    requestAnimationFrame(scrollTestimonials);
  }
  scrollTestimonials();
  testimonialTrack.addEventListener('mouseenter', () => { speed = 0; });
  testimonialTrack.addEventListener('mouseleave', () => { speed = 0.4; });
}
