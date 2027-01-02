/* background.golf
   Offers the visitor's own download, and runs the slideshow and the live
   wallpaper preview. The page works without any of it. */
(function () {
  "use strict";

  var each = Array.prototype.forEach;

  /* ── the visitor's device ───────────────────────────
     The button becomes their direct download and their setup guide opens.
     iPhone, iPad and Android visitors see the phone crops. Override for testing
     or sharing with ?platform=macos|windows|linux|ios|android. */
  var NAMES = { macos: "Mac", windows: "Windows", linux: "Linux", ios: "iPhone", android: "Android" };

  function detectPlatform() {
    var q = new URLSearchParams(location.search).get("platform");
    if (q && Object.prototype.hasOwnProperty.call(NAMES, q)) return q;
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

  function offerDownload(platform) {
    var others = document.getElementById("others");
    var link = others.querySelector('[data-platform="' + platform + '"]');
    var get = document.getElementById("get");
    get.href = link.href;
    get.querySelector("b").textContent = "Download for " + NAMES[platform];
    get.querySelector("span").textContent = link.dataset.size + " ZIP";
    others.querySelector("span").textContent = "Also for";
    link.remove();
  }

  function openGuide(platform) {
    each.call(document.querySelectorAll("#guides details"), function (d) {
      d.open = d.dataset.platform === platform;
    });
  }

  var platform = detectPlatform();
  if (platform) {
    offerDownload(platform);
    openGuide(platform);
  }

  /* ── photos that fade into each other ───────────────
     Returns show(photo, fadeMs, done). The new photo loads first and then fades
     in on top of the old one. The caption changes halfway through, when the new
     photo becomes the one you mostly see. */
  function fader(frame, captionEl, onCaption) {
    var wanted = null, showing = null, captionTimer = null;

    function caption(photo) {
      var course = document.createElement("b");
      var place = document.createElement("span");
      var credit = document.createElement("a");
      course.textContent = photo.course;
      place.textContent = photo.place;
      credit.textContent = photo.credit;
      credit.href = photo.source;
      captionEl.replaceChildren(course, " ", place, " ", credit);
      if (onCaption) onCaption(photo);
    }

    return function show(photo, fadeMs, done) {
      if (wanted === photo) return;
      wanted = photo;
      var img = new Image();
      img.alt = photo.alt;
      img.style.setProperty("--keep", photo.keep + "%");
      img.onload = function () {
        if (wanted !== photo) return;
        // End a fade that is still running, so only two photos ever mix.
        while (frame.children.length > 1) frame.firstElementChild.remove();
        if (showing) caption(showing);
        showing = photo;
        frame.style.setProperty("--fade", fadeMs + "ms");
        img.className = "entering";
        frame.appendChild(img);
        void img.offsetWidth;
        img.className = "";
        clearTimeout(captionTimer);
        captionTimer = setTimeout(caption, fadeMs / 2, photo);
        setTimeout(function () {
          while (img.parentNode && img.previousElementSibling) img.previousElementSibling.remove();
        }, fadeMs + 50);
        if (done) done();
      };
      img.onerror = function () {
        console.error("Could not load " + img.src);
        if (wanted === photo && done) done();
      };
      img.src = photo.src;
    };
  }

  /* Calls next() after a pause, but only while isOn() and while the element is on
     screen in a visible tab. Returns a function that restarts the pause. */
  function ticker(element, ms, isOn, next) {
    var timer = null, onScreen = false;
    function wait() {
      clearTimeout(timer);
      if (isOn() && onScreen && !document.hidden) timer = setTimeout(next, ms);
    }
    document.addEventListener("visibilitychange", wait);
    new IntersectionObserver(function (entries) {
      onScreen = entries[entries.length - 1].isIntersecting;
      wait();
    }, { threshold: 0.3 }).observe(element);
    return wait;
  }

  /* ── the slideshow ────────────────────────────────── */
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var show = document.getElementById("show");
  var frame = document.getElementById("frame");
  var strip = document.getElementById("strip");
  var captionEl = document.getElementById("caption");
  var controls = document.getElementById("controls");
  var playButton = document.getElementById("play");
  var links = strip.querySelectorAll("a");
  var phoneCrops = platform === "ios" || platform === "android";
  var current = 0, playing = !still;

  document.getElementById("phoneStyles").media = phoneCrops ? "all" : "not all";
  frame.querySelector("source").media = phoneCrops ? "all" : "not all";

  var photos = Array.prototype.map.call(links, function (link, i) {
    var course = link.querySelector("img").alt;
    var large = link.getAttribute("href");
    return {
      number: i + 1,
      large: large,
      src: phoneCrops ? link.dataset.phone : large,
      keep: link.dataset.keep || 50,
      course: course,
      alt: course + ". " + link.dataset.note,
      place: link.dataset.place,
      credit: link.dataset.credit,
      source: link.dataset.source
    };
  });

  function showPosition(photo) {
    document.getElementById("position").textContent = photo.number + " of " + photos.length;
  }

  function markCurrent() {
    each.call(links, function (link, i) {
      // The strip is one Tab stop; the arrow keys move through it.
      link.tabIndex = i === current ? 0 : -1;
      if (i === current) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
    var item = links[current].getBoundingClientRect();
    var box = strip.getBoundingClientRect();
    var distance = item.left + item.width / 2 - box.left - box.width / 2;
    // Jump straight there when it is far, such as from the last photo to the first.
    var glide = !still && Math.abs(distance) < 2 * box.width;
    strip.scrollBy({ left: distance, behavior: glide ? "smooth" : "auto" });
  }

  function loadNext() {
    new Image().src = photos[(current + 1) % photos.length].src;
  }

  var showPhoto = fader(frame, captionEl, showPosition);
  var wait = ticker(frame, 6000, function () { return playing; }, function () { go(current + 1, 1400); });

  function go(i, fadeMs) {
    current = (i + photos.length) % photos.length;
    markCurrent();
    showPhoto(photos[current], still ? 0 : fadeMs, function () {
      loadNext();
      wait();
    });
  }

  function setPlaying(on) {
    playing = on;
    show.classList.toggle("is-playing", on);
    playButton.setAttribute("aria-label", on ? "Pause" : "Play");
    // Screen readers hear the caption only when the visitor changes the photo.
    captionEl.setAttribute("aria-live", on ? "off" : "polite");
    wait();
  }

  function pick(i) {
    setPlaying(false);
    go(i, 350);
  }

  strip.addEventListener("click", function (e) {
    var link = e.target.closest("a");
    if (!link || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    pick(Array.prototype.indexOf.call(links, link));
  });
  controls.addEventListener("click", function (e) {
    var button = e.target.closest("button");
    if (!button) return;
    if (button === playButton) setPlaying(!playing);
    else pick(current + Number(button.dataset.step));
  });
  document.addEventListener("keydown", function (e) {
    var step = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (!step || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
    var inStrip = strip.contains(document.activeElement);
    e.preventDefault();
    pick(current + step);
    if (inStrip) links[current].focus({ preventScroll: true });
  });

  var touch = null;
  frame.addEventListener("pointerdown", function (e) {
    touch = e.pointerType === "touch" && e.isPrimary ? { x: e.clientX, y: e.clientY } : null;
  });
  frame.addEventListener("pointerup", function (e) {
    if (!touch) return;
    var dx = e.clientX - touch.x, dy = e.clientY - touch.y;
    touch = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) pick(current + (dx < 0 ? 1 : -1));
  });

  controls.hidden = false;
  showPosition(photos[0]);
  markCurrent();
  setPlaying(playing);
  window.addEventListener("load", loadNext);

  /* ── live wallpaper preview ─────────────────────────
     Starts when its section is opened. With reduced motion it stays on the first
     photo. */
  var preview = document.getElementById("preview");
  var previewButton = preview.querySelector("button");
  var previewOn = !still, previewIndex = 0;
  var wallpapers = photos.map(function (p) { return Object.assign({}, p, { src: p.large }); });
  var showWallpaper = fader(preview.querySelector(".frame"), preview.querySelector(".caption"));
  var previewWait = ticker(preview, 6000, function () { return previewOn; }, function () {
    previewIndex = (previewIndex + 1) % wallpapers.length;
    showWallpaper(wallpapers[previewIndex], 2000, previewWait);
  });

  previewButton.addEventListener("click", function () {
    previewOn = !previewOn;
    previewButton.textContent = previewOn ? "Pause" : "Play";
    preview.classList.toggle("is-paused", !previewOn);
    previewWait();
  });
  document.getElementById("live").addEventListener("toggle", function () {
    if (this.open) showWallpaper(wallpapers[previewIndex], 0);
  });
  preview.hidden = false;
  previewButton.parentNode.hidden = still;
})();
