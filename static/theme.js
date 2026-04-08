/**
 * Sightline Theme System — Light/Dark mode
 */
(function() {
  const KEY = 'sightline-theme';

  const lightCSS = `
    /* ===== BASE ===== */
    body.light { background: #f5f5f7 !important; color: #1d1d1f !important; }

    /* ===== NAV ===== */
    body.light nav,
    body.light [style*="background:rgba(0,0,0"] {
      background: rgba(245,245,247,.9) !important;
      border-bottom-color: rgba(0,0,0,.08) !important;
    }
    body.light nav a,
    body.light nav [style*="color:rgba(255"] {
      color: #6e6e73 !important;
    }
    body.light nav a:hover,
    body.light nav [style*="color:#fff"] {
      color: #1d1d1f !important;
    }
    body.light .nav-brand,
    body.light [class*="nav-brand"],
    body.light a[style*="font-weight:800"][style*="color:#fff"] {
      color: #1d1d1f !important;
    }
    /* Keep gradient CTA buttons as-is — they work on both */

    /* ===== HEADINGS & TEXT ===== */
    body.light h1, body.light h2, body.light h3 { color: #1d1d1f !important; }
    body.light p, body.light .subtitle, body.light .section-sub { color: #6e6e73 !important; }
    body.light .section, body.light .section-label, body.light label,
    body.light .stat-lbl, body.light .sum-lbl, body.light .lots-header,
    body.light .advice-label { color: #86868b !important; }

    /* Gradient text in hero — keep visible */
    body.light h1 em { background: linear-gradient(135deg,#16a34a,#0e7490,#2563eb) !important; -webkit-background-clip:text !important; -webkit-text-fill-color:transparent !important; }

    /* ===== CARDS ===== */
    body.light .card,
    body.light .plan,
    body.light .audience-card,
    body.light .stat-card,
    body.light .sum-card,
    body.light .peak-card,
    body.light .lot-card,
    body.light .lot-item,
    body.light .cam-item,
    body.light .awareness-demo,
    body.light .fee-note-inner {
      background: #fff !important;
      border-color: rgba(0,0,0,.08) !important;
      box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 4px 16px rgba(0,0,0,.03) !important;
      color: #1d1d1f !important;
    }
    body.light .plan.featured {
      border-color: rgba(59,130,246,.3) !important;
      box-shadow: 0 4px 24px rgba(59,130,246,.08) !important;
    }

    /* ===== INPUTS ===== */
    body.light input, body.light select, body.light textarea {
      background: #f0f0f2 !important;
      border-color: rgba(0,0,0,.1) !important;
      color: #1d1d1f !important;
    }
    body.light input::placeholder { color: #a1a1a6 !important; }
    body.light input:focus, body.light select:focus {
      border-color: #3b82f6 !important;
      box-shadow: 0 0 0 3px rgba(59,130,246,.12) !important;
      background: #fff !important;
    }

    /* ===== GHOST BUTTONS ===== */
    body.light .btn-ghost,
    body.light .btn-outline,
    body.light .plan-btn-ghost,
    body.light .dir-btn-x,
    body.light .btn-app {
      background: #fff !important;
      border-color: rgba(0,0,0,.12) !important;
      color: #1d1d1f !important;
    }

    /* ===== SPECIFIC TEXT ===== */
    body.light .demo-name,
    body.light .plan-features li,
    body.light .audience-features li,
    body.light .faq-q,
    body.light .cam-name,
    body.light .lot-name,
    body.light .step h3,
    body.light .plan-name,
    body.light .dir-spot,
    body.light .greeting h2,
    body.light .advice-msg,
    body.light td,
    body.light .bar-value { color: #1d1d1f !important; }

    body.light .faq-a,
    body.light .step p,
    body.light .audience-card p,
    body.light .plan-period,
    body.light .lot-meta,
    body.light .cam-source,
    body.light .info,
    body.light .free-note,
    body.light .bar-label,
    body.light .back,
    body.light .footer,
    body.light .divider span,
    body.light .free-banner p,
    body.light .hero p,
    body.light .hero-tag { color: #86868b !important; }

    /* ===== TAGS & BADGES — keep colored, slightly softer ===== */
    body.light .demo-full, body.light .tag-full, body.light .rec-full, body.light .badge-red { background: rgba(239,68,68,.08) !important; }
    body.light .demo-busy, body.light .rec-warn, body.light .badge-yellow { background: rgba(234,179,8,.08) !important; }
    body.light .demo-open, body.light .tag-open, body.light .rec-go, body.light .badge-green { background: rgba(34,197,94,.08) !important; }
    body.light .badge-blue { background: rgba(59,130,246,.08) !important; }
    body.light .demo-msg { background: rgba(34,197,94,.06) !important; border-color: rgba(34,197,94,.15) !important; color: #15803d !important; }

    /* ===== BACKGROUNDS ===== */
    body.light .how { background: rgba(0,0,0,.015) !important; }
    body.light .step-num { color: rgba(0,0,0,.05) !important; }
    body.light .lot-bar, body.light .tl-bar { background: rgba(0,0,0,.06) !important; }
    body.light .hero-tag { background: rgba(34,197,94,.06) !important; border-color: rgba(34,197,94,.15) !important; }
    body.light .advice-live, body.light #adviceBanner { background: rgba(6,182,212,.04) !important; border-color: rgba(6,182,212,.12) !important; }
    body.light .directions, body.light #directions { background: rgba(34,197,94,.04) !important; border-color: rgba(34,197,94,.1) !important; }

    /* ===== ORBS — very subtle in light ===== */
    body.light .bg-orb, body.light .orb, body.light .hero-glow { opacity: .08 !important; }
    body.light .particles .particle { background: rgba(0,0,0,.08) !important; }

    /* ===== BOTTOM NAV ===== */
    body.light .bottom-nav { background: rgba(245,245,247,.92) !important; border-top-color: rgba(0,0,0,.06) !important; }
    body.light .nav-tab { color: #86868b !important; }
    body.light .nav-tab.active { color: #1d1d1f !important; }

    /* ===== APP HEADER ===== */
    body.light .app-user { background: rgba(0,0,0,.05) !important; color: #6e6e73 !important; }
    body.light .app-brand { color: #1d1d1f !important; }

    /* ===== TABLES ===== */
    body.light th { color: #86868b !important; border-bottom-color: rgba(0,0,0,.08) !important; }
    body.light td { border-bottom-color: rgba(0,0,0,.04) !important; }
    body.light tr:hover td { background: rgba(0,0,0,.02) !important; }

    /* ===== MISC ===== */
    body.light footer { border-top-color: rgba(0,0,0,.06) !important; color: #86868b !important; }
    body.light .divider::before, body.light .divider::after { background: rgba(0,0,0,.08) !important; }
    body.light .scroll-arrow { border-color: rgba(0,0,0,.2) !important; }
    body.light .scroll-hint { color: rgba(0,0,0,.25) !important; }
    body.light .map-container { border-color: rgba(0,0,0,.08) !important; }
    body.light .health-dot.health-ok { box-shadow: 0 0 6px rgba(34,197,94,.3) !important; }
    body.light #debugStats { color: #6e6e73 !important; }
    body.light .cta::before { opacity: .15 !important; }
    body.light .free-banner::before { opacity: .5 !important; }
    body.light .snapshot { border: 1px solid rgba(0,0,0,.08) !important; }

    /* ===== ASSIGNMENT DEMO ===== */
    body.light #assignWrap {
      background: #fff !important;
      border-color: rgba(0,0,0,.08) !important;
      box-shadow: 0 4px 24px rgba(0,0,0,.04) !important;
    }
    body.light .assign-spot { border-color: rgba(0,0,0,.08) !important; color: rgba(0,0,0,.25) !important; }
    body.light .assign-spot.taken { background: rgba(239,68,68,.08) !important; }
    body.light .assign-spot.open { background: rgba(34,197,94,.06) !important; }
    body.light .car-label { color: #1d1d1f !important; }
    body.light .car-dist { color: #86868b !important; }
    body.light .assign-notif { background: #fff !important; box-shadow: 0 4px 20px rgba(0,0,0,.08) !important; }
    body.light #aisleLabel { color: rgba(0,0,0,.08) !important; }

    /* ===== DEMO SECTIONS ===== */
    body.light #cityWrap {
      background: #fff !important;
      border-color: rgba(0,0,0,.08) !important;
      box-shadow: 0 4px 24px rgba(0,0,0,.04) !important;
    }
    body.light .city-lot {
      background: #f5f5f7 !important;
      border-color: rgba(0,0,0,.08) !important;
    }
    body.light .city-lot-name { color: #1d1d1f !important; }
    body.light .city-lot-status { color: #86868b !important; }
    body.light .city-lot-bar { background: rgba(0,0,0,.06) !important; }
    body.light .driver-label { color: #6e6e73 !important; }
    body.light .city-alert {
      background: #fff !important;
      border-color: rgba(0,0,0,.1) !important;
      box-shadow: 0 8px 32px rgba(0,0,0,.08) !important;
    }
    body.light .city-alert-text { color: #1d1d1f !important; }

    /* ===== DEMO SECTION 1 ===== */
    body.light #demoWrap {
      background: #fff !important;
      border-color: rgba(0,0,0,.08) !important;
      box-shadow: 0 4px 24px rgba(0,0,0,.04) !important;
    }
    body.light #phoneFrame {
      background: #1d1d1f !important;
      border-color: rgba(0,0,0,.15) !important;
    }
    body.light #lotViz div[style*="color:rgba(255"] { color: #86868b !important; }
    body.light #lotCounter { color: #6e6e73 !important; }
    body.light #guidePath { stroke: #16a34a !important; }

    /* ===== AWARENESS SECTION ===== */
    body.light .awareness { background: #f5f5f7 !important; }
    body.light .awareness::before { opacity: .3 !important; }
    body.light .awareness-text { color: #6e6e73 !important; }
    body.light .awareness-demo {
      background: #fff !important;
      border-color: rgba(0,0,0,.08) !important;
      box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 4px 16px rgba(0,0,0,.03) !important;
    }

    /* ===== AUDIENCE BUTTONS — solid colors in light mode ===== */
    body.light .btn-green, body.light .audience-btn.btn-green {
      background: #22c55e !important;
      border-color: #22c55e !important;
      color: #fff !important;
    }
    body.light .btn-blue, body.light .audience-btn.btn-blue {
      background: #3b82f6 !important;
      border-color: #3b82f6 !important;
      color: #fff !important;
    }

    /* ===== AUDIENCE CARDS — light backgrounds ===== */
    body.light .audience-drivers {
      background: rgba(34,197,94,.04) !important;
      border-color: rgba(34,197,94,.15) !important;
    }
    body.light .audience-operators {
      background: rgba(59,130,246,.04) !important;
      border-color: rgba(59,130,246,.15) !important;
    }
    body.light .audience-tag { color: inherit !important; }
    body.light .audience-drivers .audience-tag { color: #16a34a !important; }
    body.light .audience-operators .audience-tag { color: #2563eb !important; }

    /* ===== PLAN BUTTONS ===== */
    body.light .plan-btn-primary { background: #1d1d1f !important; color: #fff !important; }
    body.light .plan-btn-primary:hover { box-shadow: 0 8px 24px rgba(0,0,0,.15) !important; }

    /* ===== CTA SECTION ===== */
    body.light .cta h2 { color: #1d1d1f !important; }
    body.light .cta p { color: #6e6e73 !important; }

    /* ===== STATS — numbers and descriptions ===== */
    body.light .stat-item .stat-num {
      background: linear-gradient(135deg,#16a34a,#0e7490) !important;
      -webkit-background-clip: text !important;
      -webkit-text-fill-color: transparent !important;
    }
    body.light .stat-item .stat-desc,
    body.light .stat-desc { color: #6e6e73 !important; }

    /* ===== FREE BANNER ===== */
    body.light .free-banner h3 { color: #1d1d1f !important; }
    body.light .free-banner h3 em { color: #16a34a !important; -webkit-text-fill-color: #16a34a !important; }

    /* ===== KEEP GRADIENT BUTTONS VISIBLE ===== */
    body.light .find-btn,
    body.light .btn-save,
    body.light .nav-cta,
    body.light .btn-white,
    body.light .plan-btn-green,
    body.light .audience-btn { color: #fff !important; }
  `;

  // Inject CSS
  const style = document.createElement('style');
  style.id = 'sl-theme';
  style.textContent = lightCSS;
  document.head.appendChild(style);

  // Apply saved theme
  const saved = localStorage.getItem(KEY) || 'dark';
  if (saved === 'light') document.body.classList.add('light');

  // Toggle button
  function addToggle() {
    const isLight = () => document.body.classList.contains('light');

    const btn = document.createElement('button');
    btn.id = 'theme-toggle';
    btn.setAttribute('aria-label', 'Toggle theme');
    btn.innerHTML = isLight() ? '&#9790;' : '&#9728;';

    const s = btn.style;
    s.position = 'fixed'; s.bottom = '24px'; s.right = '24px'; s.zIndex = '9999';
    s.width = '46px'; s.height = '46px'; s.borderRadius = '50%';
    s.border = 'none'; s.fontSize = '20px'; s.cursor = 'pointer';
    s.display = 'flex'; s.alignItems = 'center'; s.justifyContent = 'center';
    s.transition = 'all .3s'; s.padding = '0'; s.lineHeight = '1';
    s.boxShadow = '0 4px 20px rgba(0,0,0,.15)';

    function updateBtn() {
      if (isLight()) {
        s.background = '#1d1d1f'; s.color = '#fff';
        btn.innerHTML = '&#9790;';
      } else {
        s.background = 'rgba(255,255,255,.1)'; s.color = '#fff';
        btn.innerHTML = '&#9728;';
      }
    }
    updateBtn();

    btn.addEventListener('click', () => {
      document.body.classList.toggle('light');
      localStorage.setItem(KEY, isLight() ? 'light' : 'dark');
      updateBtn();
    });

    document.body.appendChild(btn);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', addToggle);
  } else {
    addToggle();
  }
})();
