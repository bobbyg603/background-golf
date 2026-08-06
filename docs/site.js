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
  Array.prototype.forEach.call(tabs, function (tab) {
    tab.addEventListener("click", function () {
      Array.prototype.forEach.call(tabs, function (t) {
        t.classList.remove("is-on");
        t.setAttribute("aria-selected", "false");
      });
      tab.classList.add("is-on");
      tab.setAttribute("aria-selected", "true");
      Array.prototype.forEach.call(document.querySelectorAll(".panel"), function (p) {
        p.classList.remove("is-on");
      });
      var panel = document.getElementById("tab-" + tab.dataset.tab);
      if (panel) panel.classList.add("is-on");
    });
  });
})();
