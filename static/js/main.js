/* ===========================================================
   CareStratum — main.js
   Toasts, theme toggle, sidebar, OTP, password strength, modals
   =========================================================== */

(function () {
  'use strict';

  // ─── Theme Toggle ────────────────────────────────────────
  const root = document.documentElement;
  const stored = localStorage.getItem('cs-theme') || 'light';
  root.setAttribute('data-theme', stored);

  window.toggleTheme = function () {
    const cur = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', cur);
    localStorage.setItem('cs-theme', cur);
    const icon = document.querySelector('.theme-icon');
    if (icon) icon.className = 'theme-icon bi ' + (cur === 'dark' ? 'bi-sun-fill' : 'bi-moon-fill');
    // re-render any chart via window.csCharts
    if (window.csCharts) {
      Object.values(window.csCharts).forEach(c => { try { c.update(); } catch (e) {} });
    }
  };

  document.addEventListener('DOMContentLoaded', () => {
    const icon = document.querySelector('.theme-icon');
    if (icon) icon.className = 'theme-icon bi ' + (stored === 'dark' ? 'bi-sun-fill' : 'bi-moon-fill');
  });

  // ─── Sidebar toggle (mobile) ─────────────────────────────
  window.toggleSidebar = function () {
    const sb = document.querySelector('.sidebar');
    if (sb) sb.classList.toggle('open');
  };

  // ─── Toast ───────────────────────────────────────────────
  function ensureContainer() {
    let c = document.querySelector('.toast-container');
    if (!c) { c = document.createElement('div'); c.className = 'toast-container'; document.body.appendChild(c); }
    return c;
  }
  window.toast = function (msg, type = 'success', title = '') {
    const c = ensureContainer();
    const t = document.createElement('div');
    t.className = 'toast ' + type;
    const titles = { success: 'Success', error: 'Error', warning: 'Notice', info: 'Info' };
    t.innerHTML = `<div class="title">${title || titles[type] || 'Info'}</div>
                   <div class="msg">${msg}</div>
                   <div class="progress"></div>`;
    c.appendChild(t);
    setTimeout(() => { t.style.animation = 'slidein 0.25s reverse'; setTimeout(() => t.remove(), 250); }, 4000);
  };

  // ─── Modal helpers ───────────────────────────────────────
  window.openModal = function (id) {
    const m = document.getElementById(id);
    if (m) m.classList.add('show');
  };
  window.closeModal = function (id) {
    const m = document.getElementById(id);
    if (m) m.classList.remove('show');
  };
  document.addEventListener('click', e => {
    if (e.target.classList.contains('cs-modal-backdrop')) e.target.classList.remove('show');
    if (e.target.dataset.openModal) openModal(e.target.dataset.openModal);
    if (e.target.dataset.closeModal) closeModal(e.target.dataset.closeModal);
  });

  // ─── Slide-out panel ─────────────────────────────────────
  window.openPanel = function (id, html) {
    const p = document.getElementById(id);
    if (!p) return;
    if (html !== undefined) {
      const body = p.querySelector('.body');
      if (body) body.innerHTML = html;
    }
    p.classList.add('open');
  };
  window.closePanel = function (id) {
    const p = document.getElementById(id);
    if (p) p.classList.remove('open');
  };

  // ─── Confirm dialog ──────────────────────────────────────
  window.confirmAction = function (msg, onYes) {
    if (window.confirm(msg)) onYes();
  };

  // ─── Password strength ───────────────────────────────────
  window.bindPasswordStrength = function (inputSel, barSel, lblSel) {
    const inp = document.querySelector(inputSel);
    if (!inp) return;
    const bar = document.querySelector(barSel);
    const lbl = document.querySelector(lblSel);
    inp.addEventListener('input', () => {
      const v = inp.value;
      let s = 0;
      if (v.length >= 8) s++;
      if (/[A-Z]/.test(v)) s++;
      if (/[0-9]/.test(v)) s++;
      if (/[^A-Za-z0-9]/.test(v)) s++;
      const colors = ['#DC2626', '#F59E0B', '#FBBF24', '#10B981', '#00796B'];
      const labels = ['Too short', 'Weak', 'Fair', 'Good', 'Strong'];
      const idx = v.length === 0 ? 0 : s;
      if (bar) { bar.style.width = (v.length === 0 ? 0 : (s * 25)) + '%'; bar.style.background = colors[idx]; }
      if (lbl) { lbl.textContent = v.length === 0 ? '' : labels[idx]; lbl.style.color = colors[idx]; }
    });
  };

  // ─── Show/hide password ──────────────────────────────────
  window.togglePassword = function (btn) {
    const target = btn.previousElementSibling;
    if (!target) return;
    const isPwd = target.type === 'password';
    target.type = isPwd ? 'text' : 'password';
    btn.innerHTML = isPwd ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
  };

  // ─── OTP boxes ───────────────────────────────────────────
  window.bindOTP = function (containerSel, hiddenSel) {
    const container = document.querySelector(containerSel);
    if (!container) return;
    const inputs = container.querySelectorAll('input[type="text"]');
    const hidden = document.querySelector(hiddenSel);

    inputs.forEach((inp, i) => {
      inp.addEventListener('input', () => {
        inp.value = inp.value.replace(/\D/g, '').slice(0, 1);
        if (inp.value && i < inputs.length - 1) inputs[i + 1].focus();
        sync();
      });
      inp.addEventListener('keydown', e => {
        if (e.key === 'Backspace' && !inp.value && i > 0) inputs[i - 1].focus();
      });
      inp.addEventListener('paste', e => {
        e.preventDefault();
        const data = (e.clipboardData || window.clipboardData).getData('text').replace(/\D/g, '').slice(0, inputs.length);
        data.split('').forEach((d, j) => { if (inputs[j]) inputs[j].value = d; });
        sync();
        const next = Math.min(data.length, inputs.length - 1);
        inputs[next].focus();
      });
    });

    function sync() {
      if (!hidden) return;
      hidden.value = Array.from(inputs).map(i => i.value).join('');
    }
  };

  // ─── Countdown ring (SVG) for OTP page ───────────────────
  window.startCountdown = function (sel, seconds, onEnd) {
    const el = document.querySelector(sel);
    if (!el) return;
    let remain = seconds;
    const tick = () => {
      const m = Math.floor(remain / 60);
      const s = String(remain % 60).padStart(2, '0');
      el.textContent = `${m}:${s}`;
      if (remain <= 0) { onEnd && onEnd(); return; }
      remain--;
      setTimeout(tick, 1000);
    };
    tick();
  };

  // ─── GSAP count-up ───────────────────────────────────────
  window.countUp = function (el, target, duration = 1.4, prefix = '', suffix = '') {
    if (!el) return;
    const obj = { v: 0 };
    const isFloat = target % 1 !== 0;
    if (window.gsap) {
      window.gsap.to(obj, {
        v: target, duration, ease: 'power2.out',
        onUpdate() { el.textContent = prefix + (isFloat ? obj.v.toFixed(1) : Math.floor(obj.v).toLocaleString()) + suffix; }
      });
    } else {
      el.textContent = prefix + (isFloat ? target.toFixed(1) : target.toLocaleString()) + suffix;
    }
  };

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-countup]').forEach(el => {
      const t = parseFloat(el.dataset.countup);
      const pref = el.dataset.prefix || '';
      const suf = el.dataset.suffix || '';
      window.countUp(el, t, 1.6, pref, suf);
    });
  });

  // ─── DataTables auto-init ────────────────────────────────
  document.addEventListener('DOMContentLoaded', () => {
    if (window.jQuery && window.jQuery.fn && window.jQuery.fn.DataTable) {
      window.jQuery('table.cs-datatable').each(function () {
        if (!window.jQuery.fn.DataTable.isDataTable(this)) {
          window.jQuery(this).DataTable({
            pageLength: 10,
            order: [],
            language: { search: '', searchPlaceholder: 'Search…' },
          });
        }
      });
    }
  });

  // ─── AOS init ────────────────────────────────────────────
  document.addEventListener('DOMContentLoaded', () => {
    if (window.AOS) { window.AOS.init({ duration: 700, once: true, offset: 60 }); }
  });

  // ─── NProgress page nav ─────────────────────────────────
  document.addEventListener('DOMContentLoaded', () => {
    if (window.NProgress) {
      window.NProgress.configure({ showSpinner: false });
      document.querySelectorAll('a[href]').forEach(a => {
        const href = a.getAttribute('href');
        if (!href || href.startsWith('#') || href.startsWith('javascript:') || a.target === '_blank') return;
        a.addEventListener('click', () => window.NProgress.start());
      });
      window.addEventListener('beforeunload', () => window.NProgress.start());
    }
  });

  // ─── Star rating input ─────────────────────────────────
  window.bindStarRating = function (containerSel, hiddenSel) {
    const c = document.querySelector(containerSel);
    if (!c) return;
    const stars = c.querySelectorAll('span');
    const hidden = document.querySelector(hiddenSel);
    stars.forEach((s, i) => {
      s.addEventListener('click', () => {
        stars.forEach((x, j) => x.classList.toggle('active', j <= i));
        if (hidden) hidden.value = i + 1;
      });
    });
  };

  // ─── Toast hookup for Django messages ───────────────────
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-django-toast]').forEach(el => {
      window.toast(el.dataset.message, el.dataset.tag || 'info');
    });
  });

})();
