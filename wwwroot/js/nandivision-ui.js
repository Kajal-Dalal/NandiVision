/* ============================================================
   NandiVision — Global Premium UI Effects
   Runs on every page
   ============================================================ */
'use strict';

(function () {

  /* ── 1. CURSOR GLOW (desktop only) ── */
  if (window.matchMedia('(pointer:fine)').matches) {
    const glow = document.createElement('div');
    glow.id = 'nv-cursor-glow';
    glow.style.cssText = `
      position:fixed;width:300px;height:300px;border-radius:50%;
      background:radial-gradient(circle,rgba(37,99,235,.08) 0%,transparent 70%);
      pointer-events:none;z-index:0;transform:translate(-50%,-50%);
      transition:opacity .3s ease;top:0;left:0;`;
    document.body.appendChild(glow);
    let mx = 0, my = 0, cx = 0, cy = 0;
    document.addEventListener('mousemove', e => { mx = e.clientX; my = e.clientY; });
    (function animGlow() {
      cx += (mx - cx) * 0.08; cy += (my - cy) * 0.08;
      glow.style.left = cx + 'px'; glow.style.top = cy + 'px';
      requestAnimationFrame(animGlow);
    })();
  }

  /* ── 2. MAGNETIC BUTTONS ── */
  function initMagneticBtns() {
    document.querySelectorAll('.btn-primary, .btn-light, .nv-fab').forEach(btn => {
      btn.addEventListener('mousemove', e => {
        const r = btn.getBoundingClientRect();
        const x = (e.clientX - r.left - r.width / 2) * 0.25;
        const y = (e.clientY - r.top - r.height / 2) * 0.25;
        btn.style.transform = `translate(${x}px,${y}px) translateY(-2px)`;
      });
      btn.addEventListener('mouseleave', () => { btn.style.transform = ''; });
    });
  }

  /* ── 3. RIPPLE EFFECT on buttons ── */
  document.addEventListener('click', e => {
    const btn = e.target.closest('.btn, .rp-action-btn, .breed-tab, .hist-filter-btn');
    if (!btn) return;
    const r = btn.getBoundingClientRect();
    const ripple = document.createElement('span');
    const size = Math.max(r.width, r.height) * 2;
    ripple.style.cssText = `
      position:absolute;width:${size}px;height:${size}px;border-radius:50%;
      background:rgba(255,255,255,.25);transform:scale(0);
      left:${e.clientX - r.left - size/2}px;top:${e.clientY - r.top - size/2}px;
      animation:nvRipple .6s ease-out forwards;pointer-events:none;`;
    if (getComputedStyle(btn).position === 'static') btn.style.position = 'relative';
    btn.style.overflow = 'hidden';
    btn.appendChild(ripple);
    setTimeout(() => ripple.remove(), 700);
  });

  /* ── 4. PAGE TRANSITION ── */
  const overlay = document.createElement('div');
  overlay.id = 'nv-page-overlay';
  overlay.style.cssText = `
    position:fixed;inset:0;background:linear-gradient(135deg,#1e3a8a,#2563eb);
    z-index:99999;pointer-events:none;opacity:0;transition:opacity .35s ease;`;
  document.body.appendChild(overlay);

  document.addEventListener('click', e => {
    const link = e.target.closest('a[href]');
    if (!link) return;
    const href = link.getAttribute('href');
    if (!href || href.startsWith('#') || href.startsWith('javascript') ||
        link.target === '_blank' || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    overlay.style.opacity = '1';
    setTimeout(() => { window.location.href = href; }, 320);
  });
  window.addEventListener('pageshow', () => { overlay.style.opacity = '0'; });

  /* ── 5. NAVBAR ACTIVE LINK INDICATOR ── */
  const path = window.location.pathname.toLowerCase();
  document.querySelectorAll('.nav-link').forEach(link => {
    const href = (link.getAttribute('href') || '').toLowerCase();
    if (href && href !== '/' && path.startsWith(href)) link.classList.add('active-page');
    else if (href === '/' && path === '/') link.classList.add('active-page');
  });

  /* ── 6. TOAST NOTIFICATION SYSTEM ── */
  window.nvToast = function (msg, type = 'info', duration = 3500) {
    let container = document.getElementById('nv-toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'nv-toast-container';
      container.style.cssText = 'position:fixed;bottom:1.5rem;right:1.5rem;z-index:9998;display:flex;flex-direction:column;gap:.5rem;';
      document.body.appendChild(container);
    }
    const icons = { success: 'fa-check-circle', error: 'fa-times-circle', info: 'fa-info-circle', warning: 'fa-exclamation-triangle' };
    const colors = { success: '#059669', error: '#dc2626', info: '#2563eb', warning: '#d97706' };
    const toast = document.createElement('div');
    toast.style.cssText = `
      display:flex;align-items:center;gap:.75rem;padding:.85rem 1.25rem;
      background:var(--nv-surface,#fff);border:1px solid var(--nv-border,#e2e8f0);
      border-left:4px solid ${colors[type]};border-radius:12px;
      box-shadow:0 8px 32px rgba(0,0,0,.15);font-size:.875rem;font-weight:600;
      color:var(--nv-dark,#0f172a);min-width:260px;max-width:360px;
      animation:toastIn .35s cubic-bezier(.34,1.56,.64,1) both;`;
    toast.innerHTML = `<i class="fas ${icons[type]}" style="color:${colors[type]};font-size:1rem;flex-shrink:0;"></i><span>${msg}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.animation = 'toastOut .3s ease forwards';
      setTimeout(() => toast.remove(), 300);
    }, duration);
  };

  /* ── 7. SMOOTH SCROLL for anchor links ── */
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const t = document.querySelector(a.getAttribute('href'));
      if (t) { e.preventDefault(); t.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    });
  });

  /* ── 8. CARD TILT on hover (global) ── */
  function initTilt() {
    document.querySelectorAll('.hist-card, .rp-card, .up-card, .how-step, .usecase-card-v2').forEach(card => {
      card.addEventListener('mousemove', e => {
        const r = card.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        card.style.transform = `perspective(800px) rotateY(${x * 6}deg) rotateX(${-y * 6}deg) translateY(-4px)`;
      });
      card.addEventListener('mouseleave', () => { card.style.transform = ''; });
    });
  }

  /* ── 9. SCROLL-TRIGGERED COUNTER ANIMATION ── */
  const counterObs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target;
      const target = parseInt(el.dataset.target || el.textContent, 10);
      if (isNaN(target)) return;
      let cur = 0;
      const step = target / 80;
      const t = setInterval(() => {
        cur = Math.min(cur + step, target);
        el.textContent = Math.floor(cur).toLocaleString();
        if (cur >= target) clearInterval(t);
      }, 16);
      counterObs.unobserve(el);
    });
  }, { threshold: 0.5 });
  document.querySelectorAll('.counter').forEach(el => counterObs.observe(el));

  /* ── 10. BACK TO TOP BUTTON ── */
  const backTop = document.createElement('button');
  backTop.id = 'nv-back-top';
  backTop.innerHTML = '<i class="fas fa-arrow-up"></i>';
  backTop.style.cssText = `
    position:fixed;bottom:5.5rem;right:2rem;width:42px;height:42px;border-radius:50%;
    background:var(--nv-surface,#fff);border:1.5px solid var(--nv-border,#e2e8f0);
    color:var(--nv-primary,#2563eb);cursor:pointer;display:flex;align-items:center;
    justify-content:center;font-size:.9rem;box-shadow:0 4px 16px rgba(0,0,0,.12);
    opacity:0;transform:translateY(10px);transition:all .3s ease;z-index:998;`;
  document.body.appendChild(backTop);
  backTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  window.addEventListener('scroll', () => {
    const show = window.scrollY > 400;
    backTop.style.opacity = show ? '1' : '0';
    backTop.style.transform = show ? 'translateY(0)' : 'translateY(10px)';
  }, { passive: true });

  /* ── 11. IMAGE LAZY LOAD with fade-in ── */
  const imgObs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        const img = e.target;
        img.style.transition = 'opacity .5s ease';
        img.style.opacity = '1';
        imgObs.unobserve(img);
      }
    });
  }, { threshold: 0.1 });
  document.querySelectorAll('img[loading="lazy"]').forEach(img => {
    img.style.opacity = '0';
    imgObs.observe(img);
  });

  /* ── 12. KEYBOARD SHORTCUT: Ctrl+K → focus search ── */
  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      const search = document.getElementById('histSearch') || document.getElementById('breed-search');
      if (search) { search.focus(); nvToast('Search focused — type to filter', 'info', 2000); }
    }
    if (e.key === 'Escape') {
      const search = document.getElementById('histSearch') || document.getElementById('breed-search');
      if (search && document.activeElement === search) search.blur();
    }
  });

  /* ── Init on DOM ready ── */
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => { initMagneticBtns(); initTilt(); });
  } else {
    initMagneticBtns(); initTilt();
  }

})();
