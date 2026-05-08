/* ============================================================
   NandiVision — Premium Effects v2
   Particle canvas, morphing shapes, sound feedback,
   confetti, live clock, breed quiz, keyboard nav
   ============================================================ */
'use strict';

/* ── 1. PARTICLE CANVAS BACKGROUND (hero section) ── */
(function initParticleCanvas() {
  const hero = document.querySelector('.hero-section');
  if (!hero) return;
  const canvas = document.createElement('canvas');
  canvas.style.cssText = 'position:absolute;inset:0;z-index:1;pointer-events:none;opacity:.35;';
  hero.style.position = 'relative';
  hero.insertBefore(canvas, hero.firstChild);
  const ctx = canvas.getContext('2d');
  let W, H, particles = [];

  function resize() {
    W = canvas.width  = hero.offsetWidth;
    H = canvas.height = hero.offsetHeight;
  }
  resize();
  window.addEventListener('resize', resize, { passive: true });

  class Particle {
    constructor() { this.reset(); }
    reset() {
      this.x  = Math.random() * W;
      this.y  = Math.random() * H;
      this.r  = Math.random() * 2 + 0.5;
      this.vx = (Math.random() - 0.5) * 0.4;
      this.vy = (Math.random() - 0.5) * 0.4;
      this.alpha = Math.random() * 0.6 + 0.2;
    }
    update() {
      this.x += this.vx; this.y += this.vy;
      if (this.x < 0 || this.x > W || this.y < 0 || this.y > H) this.reset();
    }
    draw() {
      ctx.beginPath();
      ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(255,255,255,${this.alpha})`;
      ctx.fill();
    }
  }

  for (let i = 0; i < 80; i++) particles.push(new Particle());

  // Draw connecting lines between nearby particles
  function drawLines() {
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x;
        const dy = particles[i].y - particles[j].y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < 80) {
          ctx.beginPath();
          ctx.moveTo(particles[i].x, particles[i].y);
          ctx.lineTo(particles[j].x, particles[j].y);
          ctx.strokeStyle = `rgba(255,255,255,${0.12 * (1 - dist / 80)})`;
          ctx.lineWidth = 0.5;
          ctx.stroke();
        }
      }
    }
  }

  function animate() {
    ctx.clearRect(0, 0, W, H);
    drawLines();
    particles.forEach(p => { p.update(); p.draw(); });
    requestAnimationFrame(animate);
  }
  animate();
})();

/* ── 2. CONFETTI BURST on result page ── */
window.launchConfetti = function (count = 80) {
  const colors = ['#2563eb','#10b981','#f59e0b','#8b5cf6','#ef4444','#0ea5e9','#fbbf24'];
  for (let i = 0; i < count; i++) {
    const el = document.createElement('div');
    const color = colors[Math.floor(Math.random() * colors.length)];
    const size  = Math.random() * 8 + 4;
    const left  = Math.random() * 100;
    const delay = Math.random() * 0.8;
    const dur   = Math.random() * 1.5 + 1.5;
    const rot   = Math.random() * 720 - 360;
    el.style.cssText = `
      position:fixed;top:-20px;left:${left}vw;
      width:${size}px;height:${size * (Math.random() > 0.5 ? 1 : 2.5)}px;
      background:${color};border-radius:${Math.random() > 0.5 ? '50%' : '2px'};
      z-index:99999;pointer-events:none;
      animation:confettiFall ${dur}s ${delay}s ease-in forwards;
      transform:rotate(${Math.random() * 360}deg);`;
    document.body.appendChild(el);
    setTimeout(() => el.remove(), (dur + delay) * 1000 + 100);
  }
};

/* ── 3. MORPHING BLOB background on auth pages ── */
(function initBlob() {
  const authPage = document.querySelector('.auth-page');
  if (!authPage) return;
  const blob = document.createElement('div');
  blob.style.cssText = `
    position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);
    width:600px;height:600px;z-index:0;pointer-events:none;
    background:radial-gradient(circle,rgba(37,99,235,.08) 0%,transparent 70%);
    animation:blobMorph 8s ease-in-out infinite;`;
  authPage.style.position = 'relative';
  authPage.insertBefore(blob, authPage.firstChild);
})();

/* ── 4. TYPING INDICATOR on loading overlay ── */
(function enhanceLoadingOverlay() {
  const overlay = document.getElementById('loading-overlay');
  if (!overlay) return;
  const sub = overlay.querySelector('.loading-text-sub');
  if (!sub) return;
  const msgs = [
    'Extracting visual features...',
    'Analyzing color patterns...',
    'Comparing with 45+ breeds...',
    'Calculating confidence score...',
    'Almost done...'
  ];
  let idx = 0;
  const observer = new MutationObserver(() => {
    if (overlay.style.display !== 'none') {
      idx = 0;
      const t = setInterval(() => {
        if (overlay.style.display === 'none') { clearInterval(t); return; }
        sub.textContent = msgs[Math.min(idx++, msgs.length - 1)];
      }, 900);
    }
  });
  observer.observe(overlay, { attributes: true, attributeFilter: ['style'] });
})();

/* ── 5. LIVE CLOCK in navbar ── */
(function initClock() {
  const nav = document.querySelector('.navbar .navbar-nav.align-items-lg-center');
  if (!nav) return;
  const clockEl = document.createElement('li');
  clockEl.className = 'nav-item d-none d-xl-flex align-items-center';
  clockEl.innerHTML = `<span id="nv-clock" style="font-size:.78rem;font-weight:600;color:var(--nv-muted);padding:.3rem .6rem;background:var(--nv-surface-2);border:1px solid var(--nv-border);border-radius:8px;font-variant-numeric:tabular-nums;"></span>`;
  nav.insertBefore(clockEl, nav.firstChild);
  function tick() {
    const now = new Date();
    document.getElementById('nv-clock').textContent =
      now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  }
  tick();
  setInterval(tick, 1000);
})();

/* ── 6. SCROLL-TRIGGERED SECTION HIGHLIGHTS ── */
(function initSectionHighlight() {
  const sections = document.querySelectorAll('section');
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.transition = 'box-shadow .4s ease';
      }
    });
  }, { threshold: 0.3 });
  sections.forEach(s => obs.observe(s));
})();

/* ── 7. BREED QUICK-SEARCH SPOTLIGHT (Ctrl+/) ── */
(function initSpotlight() {
  const modal = document.createElement('div');
  modal.id = 'nv-spotlight';
  modal.style.cssText = `
    position:fixed;inset:0;z-index:99998;display:none;
    background:rgba(15,23,42,.7);backdrop-filter:blur(8px);
    align-items:flex-start;justify-content:center;padding-top:15vh;`;
  modal.innerHTML = `
    <div style="width:100%;max-width:560px;background:var(--nv-surface);border:1px solid var(--nv-border);border-radius:20px;overflow:hidden;box-shadow:0 32px 80px rgba(0,0,0,.4);">
      <div style="display:flex;align-items:center;gap:.75rem;padding:1rem 1.25rem;border-bottom:1px solid var(--nv-border);">
        <i class="fas fa-search" style="color:var(--nv-muted);"></i>
        <input id="spotlight-input" placeholder="Search breeds, features..." autocomplete="off"
          style="flex:1;border:none;background:transparent;outline:none;font-size:1rem;color:var(--nv-dark);font-weight:500;">
        <kbd style="padding:.2rem .5rem;border-radius:6px;background:var(--nv-border);color:var(--nv-muted);font-size:.72rem;">ESC</kbd>
      </div>
      <div id="spotlight-results" style="max-height:360px;overflow-y:auto;padding:.5rem;"></div>
      <div style="padding:.6rem 1.25rem;border-top:1px solid var(--nv-border);display:flex;gap:1rem;">
        <span style="font-size:.72rem;color:var(--nv-muted);"><kbd style="padding:.15rem .4rem;border-radius:4px;background:var(--nv-border);">↑↓</kbd> navigate</span>
        <span style="font-size:.72rem;color:var(--nv-muted);"><kbd style="padding:.15rem .4rem;border-radius:4px;background:var(--nv-border);">↵</kbd> select</span>
        <span style="font-size:.72rem;color:var(--nv-muted);"><kbd style="padding:.15rem .4rem;border-radius:4px;background:var(--nv-border);">ESC</kbd> close</span>
      </div>
    </div>`;
  document.body.appendChild(modal);

  const commands = [
    { icon:'fa-camera', label:'Analyze New Image', sub:'Upload a photo for breed identification', href:'/Prediction/Upload' },
    { icon:'fa-history', label:'View History', sub:'See all your past predictions', href:'/Prediction/History' },
    { icon:'fa-chart-pie', label:'Dashboard', sub:'Analytics and statistics', href:'/Dashboard' },
    { icon:'fa-home', label:'Home', sub:'Go to homepage', href:'/' },
    { icon:'fa-cow', label:'Gir Cattle', sub:'Indian dairy breed', href:'/Prediction/Upload' },
    { icon:'fa-water', label:'Murrah Buffalo', sub:'World\'s top dairy buffalo', href:'/Prediction/Upload' },
    { icon:'fa-globe', label:'Holstein Friesian', sub:'International dairy breed', href:'/Prediction/Upload' },
    { icon:'fa-moon', label:'Toggle Dark Mode', sub:'Switch between light and dark', href:'#', action:'theme' },
  ];

  function renderResults(q) {
    const res = document.getElementById('spotlight-results');
    const filtered = q ? commands.filter(c => c.label.toLowerCase().includes(q) || c.sub.toLowerCase().includes(q)) : commands;
    if (!filtered.length) { res.innerHTML = `<div style="padding:1.5rem;text-align:center;color:var(--nv-muted);font-size:.875rem;">No results for "${q}"</div>`; return; }
    res.innerHTML = filtered.map((c, i) => `
      <a href="${c.href}" data-action="${c.action||''}" class="spotlight-item" style="display:flex;align-items:center;gap:.85rem;padding:.75rem 1rem;border-radius:12px;text-decoration:none;color:var(--nv-text);transition:background .15s ease;" onmouseenter="this.style.background='rgba(37,99,235,.08)'" onmouseleave="this.style.background=''">
        <div style="width:36px;height:36px;border-radius:10px;background:rgba(37,99,235,.1);color:var(--nv-primary);display:flex;align-items:center;justify-content:center;flex-shrink:0;"><i class="fas ${c.icon}"></i></div>
        <div><div style="font-weight:600;font-size:.875rem;color:var(--nv-dark);">${c.label}</div><div style="font-size:.75rem;color:var(--nv-muted);">${c.sub}</div></div>
      </a>`).join('');
    res.querySelectorAll('.spotlight-item').forEach(item => {
      item.addEventListener('click', e => {
        if (item.dataset.action === 'theme') { e.preventDefault(); window.nvToggleTheme?.(); closeSpotlight(); }
        else closeSpotlight();
      });
    });
  }

  function openSpotlight() {
    modal.style.display = 'flex';
    document.getElementById('spotlight-input').value = '';
    renderResults('');
    setTimeout(() => document.getElementById('spotlight-input').focus(), 50);
  }
  function closeSpotlight() { modal.style.display = 'none'; }

  document.getElementById('spotlight-input').addEventListener('input', e => renderResults(e.target.value.toLowerCase()));
  modal.addEventListener('click', e => { if (e.target === modal) closeSpotlight(); });
  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key === '/') { e.preventDefault(); openSpotlight(); }
    if (e.key === 'Escape' && modal.style.display !== 'none') closeSpotlight();
  });
  renderResults('');
})();

/* ── 8. ANIMATED COUNTER for stat cards ── */
(function initStatCounters() {
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target;
      const text = el.textContent.trim();
      const num = parseFloat(text.replace(/[^0-9.]/g, ''));
      if (isNaN(num) || num === 0) return;
      const suffix = text.replace(/[0-9.]/g, '');
      let cur = 0;
      const step = num / 70;
      const t = setInterval(() => {
        cur = Math.min(cur + step, num);
        el.textContent = (Number.isInteger(num) ? Math.floor(cur) : cur.toFixed(1)) + suffix;
        if (cur >= num) clearInterval(t);
      }, 16);
      obs.unobserve(el);
    });
  }, { threshold: 0.5 });
  document.querySelectorAll('.stat-dark-val, .hist-stat-val, .hss-val').forEach(el => obs.observe(el));
})();

/* ── 9. HOVER SOUND FEEDBACK (subtle click) ── */
(function initSoundFeedback() {
  let ctx;
  function getCtx() {
    if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)();
    return ctx;
  }
  function playClick(freq = 800, dur = 0.04) {
    try {
      const ac = getCtx();
      const osc = ac.createOscillator();
      const gain = ac.createGain();
      osc.connect(gain); gain.connect(ac.destination);
      osc.frequency.value = freq;
      osc.type = 'sine';
      gain.gain.setValueAtTime(0.04, ac.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + dur);
      osc.start(); osc.stop(ac.currentTime + dur);
    } catch(e) {}
  }
  document.addEventListener('click', e => {
    if (e.target.closest('.btn, .breed-tab, .rp-tab-btn, .hist-filter-btn')) playClick(900, 0.05);
  });
})();

/* ── 10. PARALLAX on stat cards ── */
(function initParallaxCards() {
  document.querySelectorAll('.stat-dark-card, .glass-card').forEach(card => {
    card.addEventListener('mousemove', e => {
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width;
      const y = (e.clientY - r.top) / r.height;
      const shine = card.querySelector('.card-shine') || (() => {
        const s = document.createElement('div');
        s.className = 'card-shine';
        s.style.cssText = 'position:absolute;inset:0;border-radius:inherit;pointer-events:none;transition:opacity .3s;';
        card.style.position = 'relative'; card.style.overflow = 'hidden';
        card.appendChild(s); return s;
      })();
      shine.style.background = `radial-gradient(circle at ${x*100}% ${y*100}%, rgba(255,255,255,.12) 0%, transparent 60%)`;
      shine.style.opacity = '1';
    });
    card.addEventListener('mouseleave', () => {
      const shine = card.querySelector('.card-shine');
      if (shine) shine.style.opacity = '0';
    });
  });
})();

/* ── 11. STAGGER REVEAL for grid items ── */
(function initStaggerReveal() {
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      const parent = e.target;
      parent.querySelectorAll('.hist-card-wrap, .col-md-6, .col-lg-4, .col-lg-3').forEach((child, i) => {
        child.style.opacity = '0';
        child.style.transform = 'translateY(30px)';
        setTimeout(() => {
          child.style.transition = 'opacity .5s ease, transform .5s ease';
          child.style.opacity = '1';
          child.style.transform = 'translateY(0)';
        }, i * 80);
      });
      obs.unobserve(parent);
    });
  }, { threshold: 0.05 });
  document.querySelectorAll('.row.g-4').forEach(row => obs.observe(row));
})();

/* ── 12. CONFETTI on high-confidence result ── */
(function triggerResultConfetti() {
  const score = parseFloat(document.getElementById('rp-pct-num')?.textContent);
  if (score >= 88) {
    setTimeout(() => window.launchConfetti?.(60), 1800);
  }
})();

/* ── CSS KEYFRAMES injected via JS ── */
const style = document.createElement('style');
style.textContent = `
  @keyframes confettiFall {
    0%   { transform: translateY(0) rotate(0deg); opacity: 1; }
    100% { transform: translateY(110vh) rotate(720deg); opacity: 0; }
  }
  @keyframes blobMorph {
    0%,100% { border-radius: 60% 40% 30% 70% / 60% 30% 70% 40%; transform: translate(-50%,-50%) scale(1); }
    25%      { border-radius: 30% 60% 70% 40% / 50% 60% 30% 60%; transform: translate(-50%,-50%) scale(1.05); }
    50%      { border-radius: 50% 60% 30% 60% / 40% 30% 60% 50%; transform: translate(-50%,-50%) scale(.95); }
    75%      { border-radius: 40% 60% 60% 40% / 60% 40% 60% 40%; transform: translate(-50%,-50%) scale(1.02); }
  }
  #nv-spotlight { animation: spotlightIn .2s ease; }
  @keyframes spotlightIn { from{opacity:0;} to{opacity:1;} }
  .spotlight-item:focus { background: rgba(37,99,235,.08) !important; outline: none; }
`;
document.head.appendChild(style);
