/* New Breeze Tailors - lightweight 3D effects (vanilla JS, no dependencies) */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  function onReady(fn) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', fn);
    } else {
      fn();
    }
  }

  onReady(function () {
    initThemeSwitcher();
    initScrollEffects();

    var targets = collectRevealTargets();
    if (reduceMotion || !('IntersectionObserver' in window)) {
      targets.forEach(function (el) {
        el.classList.add('nb-reveal', 'is-visible');
      });
    } else {
      initReveal(targets);
    }

    if (!reduceMotion && finePointer) {
      initCardTilt();
      initHeroParallax();
    }
  });

  /* ---------- Live four-palette theme switcher ---------- */

  function initThemeSwitcher() {
    var root = document.documentElement;
    var buttons = document.querySelectorAll('.theme-swatch[data-theme-choice]');
    var themeColours = {
      'navy-ivory': '#0F172A',
      'emerald-cream': '#0D2B24',
      'burgundy-linen': '#3B111C',
      'midnight-gold': '#0B0F17'
    };

    if (!buttons.length) {
      return;
    }

    function setTheme(theme, persist) {
      if (!Object.prototype.hasOwnProperty.call(themeColours, theme)) {
        theme = 'navy-ivory';
      }

      root.setAttribute('data-theme', theme);
      Array.prototype.forEach.call(buttons, function (button) {
        var isActive = button.getAttribute('data-theme-choice') === theme;
        button.classList.toggle('is-active', isActive);
        button.setAttribute('aria-pressed', isActive ? 'true' : 'false');
      });

      var themeMeta = document.querySelector('meta[name="theme-color"]');
      if (themeMeta) {
        themeMeta.setAttribute('content', themeColours[theme]);
      }

      if (persist) {
        try {
          window.localStorage.setItem('nb_theme', theme);
        } catch (error) {
          /* The visual switch should still work when storage is unavailable. */
        }
      }
    }

    setTheme(root.getAttribute('data-theme') || 'navy-ivory', false);
    Array.prototype.forEach.call(buttons, function (button) {
      button.addEventListener('click', function () {
        setTheme(button.getAttribute('data-theme-choice'), true);
      });
    });
  }

  /* ---------- Sticky glass navigation + scroll progress ---------- */

  function initScrollEffects() {
    var header = document.querySelector('.site-header');
    var progress = document.querySelector('.scroll-progress');
    var ticking = false;

    function update() {
      var scrollTop = window.scrollY || window.pageYOffset || 0;
      var scrollable = document.documentElement.scrollHeight - window.innerHeight;
      var amount = scrollable > 0 ? Math.max(0, Math.min(1, scrollTop / scrollable)) : 0;

      if (progress) {
        progress.style.transform = 'scaleX(' + amount + ')';
      }

      if (header) {
        header.classList.toggle('is-scrolled', scrollTop > 40);
      }
      ticking = false;
    }

    function scheduleUpdate() {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    }

    window.addEventListener('scroll', scheduleUpdate, { passive: true });
    window.addEventListener('resize', scheduleUpdate);
    update();
  }

  /* ---------- Scroll reveal ---------- */

  function collectRevealTargets() {
    var targets = [];

    function add(el) {
      if (el && targets.indexOf(el) === -1) {
        targets.push(el);
      }
    }

    var groups = [
      '.page-hero .container > *',
      '.process-grid > *',
      '.section-heading',
      '.filter-tabs',
      '.catalog-filters',
      '.center-cta',
      '.visit-grid > *',
      '.detail-grid > *',
      '.contact-grid > *',
      '.error-page .container > *'
    ];

    groups.forEach(function (selector) {
      Array.prototype.forEach.call(document.querySelectorAll(selector), add);
    });

    Array.prototype.forEach.call(
      document.querySelectorAll('.service-card, .product-card'),
      function (card) {
        var col = card.parentElement;
        add(col && /\bcol-/.test(col.className) ? col : card);
      }
    );

    /* Drop nested targets so a child never hides inside a hidden parent. */
    return targets.filter(function (el) {
      return !targets.some(function (other) {
        return other !== el && other.contains(el);
      });
    });
  }

  function initReveal(targets) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) {
          return;
        }
        var el = entry.target;
        observer.unobserve(el);
        el.classList.add('is-visible');
        window.setTimeout(function () {
          el.style.willChange = 'auto';
        }, 1200);
      });
    }, { root: null, rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

    targets.forEach(function (el) {
      el.classList.add('nb-reveal');
      var delay = getStaggerDelay(el);
      if (delay) {
        el.style.transitionDelay = delay + 'ms';
      }
      observer.observe(el);
    });
  }

  function getStaggerDelay(el) {
    var parent = el.parentElement;
    if (!parent) {
      return 0;
    }
    var siblings = Array.prototype.filter.call(parent.children, function (child) {
      return child.classList && child.classList.contains('nb-reveal');
    });
    var index = siblings.indexOf(el);
    if (index < 0) {
      return 0;
    }
    return Math.min(index, 3) * 90;
  }

  /* ---------- Card 3D tilt + sheen ---------- */

  function initCardTilt() {
    var MAX_TILT = 7; /* degrees, subtle on purpose */
    var cards = document.querySelectorAll('.service-card, .product-card');

    Array.prototype.forEach.call(cards, function (card) {
      var raf = null;
      var hovering = false;
      var cur = { rx: 0, ry: 0, mx: 50, my: 30 };
      var tgt = { rx: 0, ry: 0, mx: 50, my: 30 };
      var keys = ['rx', 'ry', 'mx', 'my'];
      var speed = { rx: 0.14, ry: 0.14, mx: 0.2, my: 0.2 };

      card.classList.add('nb-tilt-ready');

      function apply() {
        card.style.setProperty('--nb-rx', cur.rx.toFixed(3) + 'deg');
        card.style.setProperty('--nb-ry', cur.ry.toFixed(3) + 'deg');
        card.style.setProperty('--nb-mx', cur.mx.toFixed(2) + '%');
        card.style.setProperty('--nb-my', cur.my.toFixed(2) + '%');
      }

      function step() {
        var moving = false;
        keys.forEach(function (key) {
          var diff = tgt[key] - cur[key];
          cur[key] += diff * speed[key];
          if (Math.abs(diff) > 0.008) {
            moving = true;
          }
        });
        apply();
        if (moving) {
          raf = window.requestAnimationFrame(step);
        } else {
          raf = null;
          if (!hovering) {
            card.classList.remove('nb-tilting');
          }
        }
      }

      function kick() {
        if (!raf) {
          raf = window.requestAnimationFrame(step);
        }
      }

      card.addEventListener('pointermove', function (event) {
        if (event.pointerType && event.pointerType !== 'mouse') {
          return;
        }
        var rect = card.getBoundingClientRect();
        if (!rect.width || !rect.height) {
          return;
        }
        var px = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
        var py = Math.max(0, Math.min(1, (event.clientY - rect.top) / rect.height));

        if (!hovering) {
          hovering = true;
          card.classList.add('nb-tilting');
          cur.mx = tgt.mx = px * 100;
          cur.my = tgt.my = py * 100;
        }

        tgt.rx = (py - 0.5) * 2 * MAX_TILT;
        tgt.ry = -(px - 0.5) * 2 * MAX_TILT;
        tgt.mx = px * 100;
        tgt.my = py * 100;
        kick();
      });

      function release() {
        if (!hovering) {
          return;
        }
        hovering = false;
        tgt.rx = 0;
        tgt.ry = 0;
        kick();
      }

      card.addEventListener('pointerleave', release);
      card.addEventListener('pointercancel', release);
    });
  }

  /* ---------- Hero parallax ---------- */

  function initHeroParallax() {
    var hero = document.querySelector('.hero');
    if (!hero) {
      return;
    }
    var content = hero.querySelector('.hero-content');
    if (!content) {
      return;
    }

    var cur = { x: 0, y: 0, fx: 0, fy: 0 };
    var tgt = { x: 0, y: 0, fx: 0, fy: 0 };
    var keys = ['x', 'y', 'fx', 'fy'];
    var raf = null;
    var visible = true;
    var mouseX = 0;
    var mouseY = 0;

    function apply() {
      if (window.innerWidth >= 1200) {
        hero.style.setProperty('--nb-hero-x', cur.x.toFixed(2) + 'px');
        hero.style.setProperty('--nb-hero-y', cur.y.toFixed(2) + 'px');
      }
      content.style.setProperty('--nb-hero-fg-x', cur.fx.toFixed(2) + 'px');
      content.style.setProperty('--nb-hero-fg-y', cur.fy.toFixed(2) + 'px');
    }

    function step() {
      var moving = false;
      keys.forEach(function (key) {
        var diff = tgt[key] - cur[key];
        cur[key] += diff * 0.1;
        if (Math.abs(diff) > 0.03) {
          moving = true;
        }
      });
      apply();
      if (moving && visible) {
        raf = window.requestAnimationFrame(step);
      } else {
        raf = null;
      }
    }

    function kick() {
      if (!raf && visible) {
        raf = window.requestAnimationFrame(step);
      }
    }

    function update() {
      var scroll = Math.min(window.scrollY || window.pageYOffset || 0, 360);
      /* Background drifts a little; foreground moves slightly more and opposite. */
      tgt.x = -mouseX * 24;
      tgt.y = -mouseY * 16 + scroll * 0.03;
      tgt.fx = mouseX * 18;
      tgt.fy = mouseY * 12 - scroll * 0.04;
      kick();
    }

    hero.addEventListener('pointermove', function (event) {
      if (event.pointerType && event.pointerType !== 'mouse') {
        return;
      }
      var rect = hero.getBoundingClientRect();
      if (!rect.width || !rect.height) {
        return;
      }
      mouseX = Math.max(-0.5, Math.min(0.5, (event.clientX - rect.left) / rect.width - 0.5));
      mouseY = Math.max(-0.5, Math.min(0.5, (event.clientY - rect.top) / rect.height - 0.5));
      update();
    });

    hero.addEventListener('pointerleave', function () {
      mouseX = 0;
      mouseY = 0;
      update();
    });

    window.addEventListener('scroll', function () {
      if (!visible) {
        return;
      }
      update();
    }, { passive: true });

    if ('IntersectionObserver' in window) {
      var heroObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          visible = entry.isIntersecting;
          if (visible) {
            update();
          }
        });
      }, { threshold: 0 });
      heroObserver.observe(hero);
    }
  }
})();
