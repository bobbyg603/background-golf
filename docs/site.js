/* background.golf
   Offers the visitor's own download, enlarges photos, and runs the live
   wallpaper preview. The page works without any of it. */
(function () {
  "use strict";

  var each = Array.prototype.forEach;

  /* ── the visitor's device ───────────────────────────
     The button becomes their direct download and their setup guide opens.
     Narrow screens already get the phone crops from the markup; an iPad, or
     ?platform=ios on a wide screen, gets them here. Override for testing or
     sharing with ?platform=macos|windows|linux|ios|android. */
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

  function showPhoneCrops() {
    document.getElementById("wall").classList.add("phones");
    each.call(document.querySelectorAll("#wall .group source"), function (source) {
      source.media = "all";
    });
  }

  var platform = detectPlatform();
  if (platform) {
    offerDownload(platform);
    openGuide(platform);
  }
  if (platform === "ios" || platform === "android") showPhoneCrops();

  /* ── the enlarged photo ───────────────────────────── */
  var figures = document.querySelectorAll("#wall figure");
  var viewer = document.getElementById("viewer");
  var viewed = 0;

  // A figure's course, place and credit, copied so they always belong together.
  function captionOf(figure) {
    return Array.prototype.slice.call(figure.querySelector("figcaption").cloneNode(true).childNodes);
  }

  function enlarge(i) {
    viewed = (i + figures.length) % figures.length;
    var figure = figures[viewed];
    var img = viewer.querySelector("img");
    // Clear the old photo first, so the new credit never sits under it.
    img.removeAttribute("src");
    img.alt = figure.querySelector("img").alt;
    img.src = figure.querySelector("a").href;
    viewer.querySelector("p").replaceChildren.apply(viewer.querySelector("p"), captionOf(figure));
  }

  each.call(figures, function (figure, i) {
    figure.querySelector("a").addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      enlarge(i);
      viewer.showModal();
    });
  });

  viewer.addEventListener("click", function (e) {
    if (e.target.dataset.step) enlarge(viewed + Number(e.target.dataset.step));
    if ("close" in e.target.dataset) viewer.close();
  });
  viewer.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") enlarge(viewed - 1);
    if (e.key === "ArrowRight") enlarge(viewed + 1);
  });
  // Return to the photo last seen, which may not be the one that was opened.
  viewer.addEventListener("close", function () {
    figures[viewed].querySelector("a").focus();
  });

  /* ── live wallpaper preview ─────────────────────────
     Shows the wall's large photos. Runs only while it is open and on screen.
     With reduced motion it stays on the first photo. The caption changes halfway
     through the fade, when the new photo becomes the one you see. */
  var SHOW_MS = 6000, FADE_MS = 2000;
  var preview = document.getElementById("preview");
  var stage = preview.querySelector(".stage");
  var pause = preview.querySelector("button");
  var layers = stage.querySelectorAll(".layer");
  var photos = document.querySelectorAll("#wall .half, #wall .lead2, #wall .lead4");
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var next = 0, front = 0, timer = null, paused = false, onScreen = false, started = false;

  function caption(figure) {
    var el = stage.querySelector("figcaption");
    el.replaceChildren.apply(el, captionOf(figure));
  }

  function step() {
    var figure = photos[next];
    var back = layers[1 - front];
    var img = back.querySelector("img");
    next = (next + 1) % photos.length;
    img.onload = function () {
      back.style.setProperty("--dx", (Math.random() * 3 - 1.5).toFixed(2) + "%");
      back.style.setProperty("--dy", (Math.random() * 3 - 1.5).toFixed(2) + "%");
      back.classList.remove("animate");
      void img.offsetWidth;
      back.classList.add("animate", "visible");
      layers[front].classList.remove("visible");
      front = 1 - front;
      if (started) setTimeout(caption, FADE_MS / 2, figure);
      else caption(figure);
      started = true;
      schedule();
    };
    img.onerror = function () {
      console.error("Could not load " + img.src);
      schedule();
    };
    img.src = figure.querySelector("a").href;
  }

  function schedule() {
    clearTimeout(timer);
    if (still || paused || !onScreen || document.hidden) return;
    timer = setTimeout(step, SHOW_MS);
  }

  preview.hidden = false;
  pause.hidden = false;
  pause.parentNode.hidden = still;
  pause.addEventListener("click", function () {
    paused = !paused;
    pause.textContent = paused ? "Play" : "Pause";
    stage.classList.toggle("is-paused", paused);
    schedule();
  });
  document.addEventListener("visibilitychange", schedule);
  new IntersectionObserver(function (entries) {
    onScreen = entries[entries.length - 1].isIntersecting;
    if (onScreen && !started) step();
    else schedule();
  }, { threshold: 0.2 }).observe(stage);
})();
