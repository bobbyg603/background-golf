/* Golf Course Wallpapers — site behaviour
   Drives the hero rotation, the live-wallpaper demo, and the install tabs. */
(function () {
  "use strict";

  var HERO = [
    { src: "img/hero-20.jpg", course: "Old Head Golf Links",       where: "County Cork, Ireland" },
    { src: "img/hero-13.jpg", course: "Turnberry, Ailsa Course",   where: "Ayrshire, Scotland" },
    { src: "img/hero-25.jpg", course: "Vestmannaeyjar Golf Club",  where: "Heimaey, Iceland" },
    { src: "img/hero-33.jpg", course: "Banff Springs Golf Course", where: "Alberta, Canada" },
    { src: "img/hero-38.jpg", course: "Ko Olina Golf Club",        where: "Oahu, Hawaii" },
    { src: "img/hero-06.jpg", course: "Lofoten Links",             where: "Lofoten Islands, Norway" },
    { src: "img/hero-08.jpg", course: "Ballybunion Golf Club",     where: "County Kerry, Ireland" },
    { src: "img/hero-46.jpg", course: "TPC Harding Park",          where: "San Francisco, USA" }
  ];

  /* Cross-fading slideshow with a slow drifting zoom — the same effect the
     live wallpaper page uses, so the hero doubles as an honest preview. */
  function Slideshow(stage, items, opts) {
    opts = opts || {};
    var duration = opts.duration || 7000;
    // Must match the .hero-layer opacity transition in style.css. The caption
    // is swapped at the midpoint of the cross-fade, not at its start —
    // otherwise it names the incoming course while the outgoing photo is
    // still on screen, which misattributes the photograph for ~2 seconds.
    var fadeMs = opts.fadeMs || 2200;
    var layers = stage.querySelectorAll(".hero-layer");
    if (!layers.length || !items.length) return;

    var front = 0, index = 0, timer = null;

    function motion(layer) {
      var img = layer.querySelector("img");
      var dx = (Math.random() * 3.4 - 1.7).toFixed(2) + "%";
      var dy = (Math.random() * 3.4 - 1.7).toFixed(2) + "%";
      var zoomIn = Math.random() < 0.6;
      var s = layer.style;
      s.setProperty("--dur", (duration / 1000 + 2.4) + "s");
      s.setProperty("--s0", zoomIn ? 1 : 1.08);
      s.setProperty("--s1", zoomIn ? 1.08 : 1);
      s.setProperty("--x0", zoomIn ? "0%" : dx);
      s.setProperty("--y0", zoomIn ? "0%" : dy);
      s.setProperty("--x1", zoomIn ? dx : "0%");
      s.setProperty("--y1", zoomIn ? dy : "0%");
      s.setProperty("--ox", (36 + Math.random() * 28).toFixed(1) + "%");
      s.setProperty("--oy", (36 + Math.random() * 28).toFixed(1) + "%");
      layer.classList.remove("animate");
      void img.offsetWidth;
      layer.classList.add("animate");
    }

    function show(n, immediate) {
      var item = items[n % items.length];
      var pre = new Image();
      pre.onload = function () {
        var back = layers[1 - front];
        back.querySelector("img").src = item.src;
        motion(back);
        if (immediate) back.style.transition = "none";
        back.classList.add("visible");
        if (immediate) { void back.offsetWidth; back.style.transition = ""; }
        layers[front].classList.remove("visible");
        front = 1 - front;
        if (opts.onShow) {
          if (immediate) opts.onShow(item);
          else setTimeout(function () { opts.onShow(item); }, fadeMs / 2);
        }
        queue();
      };
      pre.onerror = function () {          // skip a missing asset instead of stalling
        index = (index + 1) % items.length;
        if (items.length > 1) show(index, immediate);
      };
      pre.src = item.src;
    }

    function queue() {
      clearTimeout(timer);
      if (document.hidden || items.length < 2) return;
      timer = setTimeout(function () {
        if (opts.onLeave) opts.onLeave();
        index = (index + 1) % items.length;
        show(index, false);
      }, duration);
    }

    document.addEventListener("visibilitychange", function () {
      if (document.hidden) clearTimeout(timer); else queue();
    });

    show(index, true);
  }

  // hero
  var heroStage = document.getElementById("heroStage");
  var creditEl = document.getElementById("heroCredit");
  if (heroStage) {
    var cb = creditEl && creditEl.querySelector("b");
    var cs = creditEl && creditEl.querySelector("span");
    Slideshow(heroStage, HERO, {
      duration: 7000,
      onShow: function (item) {
        if (creditEl) creditEl.classList.remove("fading");
        if (cb) cb.textContent = item.course;
        if (cs) cs.textContent = item.where;
      },
      onLeave: function () {
        if (creditEl) creditEl.classList.add("fading");
      }
    });
  }

  // live-wallpaper demo (same images, slower — it is standing in for a desktop)
  var demo = document.getElementById("demoStage");
  if (demo) {
    var shuffled = HERO.slice().sort(function () { return Math.random() - 0.5; });
    Slideshow(demo, shuffled, { duration: 5200 });
  }

  // install tabs
  var tabs = document.querySelectorAll(".tab");

  function activateTab(name) {
    var tab = document.querySelector('.tab[data-tab="' + name + '"]');
    if (!tab) return;
    Array.prototype.forEach.call(tabs, function (t) {
      t.classList.remove("is-on");
      t.setAttribute("aria-selected", "false");
    });
    tab.classList.add("is-on");
    tab.setAttribute("aria-selected", "true");
    Array.prototype.forEach.call(document.querySelectorAll(".panel"), function (p) {
      p.classList.remove("is-on");
    });
    var panel = document.getElementById("tab-" + name);
    if (panel) panel.classList.add("is-on");
  }

  Array.prototype.forEach.call(tabs, function (tab) {
    tab.addEventListener("click", function () { activateTab(tab.dataset.tab); });
  });

  /* ── platform detection ─────────────────────────────
     The browser already knows what device this is, so the primary button
     becomes that platform's direct download, the matching install tab is
     preselected, and the headline stops saying "desktop" to phone users.
     Without JS the page stays generic and every pack is listed. Override
     for testing or sharing with ?platform=macos|windows|linux|ios|android. */
  var DL = "https://github.com/bobbyg603/background-golf/releases/latest/download/";
  var PLATFORMS = {
    macos:   { label: "Download for Mac",     sub: "3456×2234 · 16:10",   zip: "background-golf-16x10.zip" },
    windows: { label: "Download for Windows", sub: "3840×2160 · 4K",      zip: "background-golf-16x9.zip" },
    linux:   { label: "Download for Linux",   sub: "3840×2160 · 4K",      zip: "background-golf-16x9.zip" },
    ios:     { label: "Download for iPhone",  sub: "1290×2796 · portrait", zip: "background-golf-ios.zip" },
    android: { label: "Download for Android", sub: "1440×3120 · portrait", zip: "background-golf-android.zip" }
  };

  function detectPlatform() {
    var q = new URLSearchParams(location.search).get("platform");
    if (q && PLATFORMS[q]) return q;
    var ua = navigator.userAgent || "";
    var plat = (navigator.userAgentData && navigator.userAgentData.platform) || "";
    if (/android/i.test(ua) || /android/i.test(plat)) return "android";
    if (/iphone|ipad|ipod/i.test(ua)) return "ios";
    // iPadOS 13+ reports itself as a Mac; multitouch gives it away
    if (/mac/i.test(ua + plat) && navigator.maxTouchPoints > 1) return "ios";
    if (/mac/i.test(plat) || /Macintosh/.test(ua)) return "macos";
    if (/win/i.test(plat) || /Windows/.test(ua)) return "windows";
    if (/linux|x11|cros/i.test(ua + plat)) return "linux";
    return null;
  }

  function applyPlatform(pl) {
    var meta = PLATFORMS[pl];
    if (!meta) return;
    var main = document.getElementById("ctaMain");
    if (main) {
      main.href = DL + meta.zip;
      // Without JS this button opens the releases page, so the markup carries
      // target="_blank". It is now a direct file download, which never
      // navigates away — a new tab would flash open and close for nothing.
      main.removeAttribute("target");
      main.removeAttribute("rel");
      var label = document.getElementById("ctaLabel");
      var sub = document.getElementById("ctaSub");
      if (label) label.textContent = meta.label;
      if (sub) sub.textContent = meta.sub;
    }
    // Rebuild the "Also for" line without the platform now in the button
    var alt = document.getElementById("ctaAlt");
    if (alt) {
      var current = alt.querySelector('[data-platform="' + pl + '"]');
      if (current) {
        var next = current.nextSibling;   // trailing "·" text node
        if (next && next.nodeType === 3) next.parentNode.removeChild(next);
        current.parentNode.removeChild(current);
      }
    }
    var where = document.getElementById("heroWhere");
    var isPhone = pl === "ios" || pl === "android";
    if (where) {
      where.textContent = isPhone ? "in your pocket." : "on your desktop.";
    }
    if (isPhone) {
      // Phone visitors preview what they would actually download: swap the
      // gallery to the portrait crops. The desktop-oriented mockup section
      // becomes redundant then, so it is dropped, and its honest-crop note
      // moves into the gallery sub line.
      var grid = document.getElementById("galleryGrid");
      if (grid) {
        grid.classList.add("is-portrait");
        Array.prototype.forEach.call(grid.querySelectorAll("img[data-portrait]"), function (img) {
          img.src = img.dataset.portrait;
        });
      }
      var sub = document.getElementById("gallerySub");
      if (sub) {
        sub.textContent = "Shown as the portrait crop your phone pack contains — " +
          "the middle of each landscape photograph, credit intact in the corner.";
      }
      var phoneSection = document.getElementById("phone");
      if (phoneSection) phoneSection.style.display = "none";
    }
    activateTab(pl);
  }

  applyPlatform(detectPlatform());
})();
