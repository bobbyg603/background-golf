/* background.golf
   Offers the visitor's own download, switches the large photo, and runs the
   live wallpaper preview. The page works without any of it. */
(function () {
  "use strict";

  var each = Array.prototype.forEach;

  /* ── the visitor's device ───────────────────────────
     The button becomes their direct download, their setup guide opens, and
     phones see the gallery as the portrait crops they would get. Override for
     testing or sharing with ?platform=macos|windows|linux|ios|android. */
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
    var row = document.querySelector('#sizes tr[data-platform="' + platform + '"]');
    var get = document.getElementById("get");
    get.href = row.querySelector("a").href;
    get.querySelector("b").textContent = "Download for " + NAMES[platform];
    get.querySelector("span").textContent =
      row.cells[1].textContent + ", " + row.cells[2].textContent + " ZIP";
    row.hidden = true;
    document.querySelector("#sizes caption").textContent = "Other devices";
  }

  function openGuide(platform) {
    each.call(document.querySelectorAll("#guides details"), function (d) {
      d.open = d.dataset.platform === platform;
    });
  }

  function showPhoneCrops() {
    each.call(document.querySelectorAll("#gallery .shots"), function (shots) {
      shots.classList.add("is-portrait");
    });
    each.call(document.querySelectorAll("#gallery img"), function (img) {
      img.removeAttribute("srcset");
      img.width = 360;
      img.height = 780;
      img.src = img.dataset.portrait;
    });
    document.getElementById("photosNote").textContent =
      "Shown as they are cropped in the phone packs, with the course, photographer and license " +
      "printed small near the bottom.";
  }

  var platform = detectPlatform();
  if (platform) {
    offerDownload(platform);
    openGuide(platform);
  }
  if (platform === "ios" || platform === "android") showPhoneCrops();

  /* ── the large photo ──────────────────────────────── */
  var view = document.getElementById("view");
  var picks = document.querySelectorAll("#picks a");
  var latestPick = null;

  function describe(link) {
    return {
      src: link.getAttribute("href"),
      course: link.querySelector("img").alt,
      where: link.dataset.where,
      credit: link.dataset.credit
    };
  }

  function pick(link) {
    var photo = describe(link);
    var source = view.querySelector("source");
    var narrow = photo.src.replace("hero-", "square-");
    latestPick = link;
    each.call(picks, function (a) { a.removeAttribute("aria-current"); });
    link.setAttribute("aria-current", "true");

    // Load first, then swap photo and caption together, so the caption never
    // credits the wrong photographer.
    var next = new Image();
    next.onload = function () {
      if (latestPick !== link) return;
      var img = view.querySelector("img");
      source.srcset = narrow;
      img.src = photo.src;
      img.alt = photo.course;
      view.querySelector("b").textContent = photo.course;
      view.querySelector("span").textContent = photo.where;
      view.querySelector("small").textContent = "Photo: " + photo.credit;
    };
    next.onerror = function () { console.error("Could not load " + next.src); };
    next.src = window.matchMedia(source.media).matches ? narrow : photo.src;
  }

  each.call(picks, function (link) {
    link.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      pick(link);
    });
  });

  /* ── live wallpaper preview ─────────────────────────
     Runs only while it is on screen. With reduced motion it stays on the first
     photo. The caption changes halfway through the fade, when the new photo
     becomes the one you see. */
  var SHOW_MS = 6000, FADE_MS = 2000;
  var stage = document.getElementById("stage");
  var pause = document.getElementById("pause");
  var layers = stage.querySelectorAll(".layer");
  // Starts on photo 51, which is already in the markup.
  var photos = Array.prototype.map.call(picks, describe);
  var index = 3, front = 0, timer = null, paused = false, onScreen = false;

  function step() {
    index = (index + 1) % photos.length;
    var photo = photos[index];
    var back = layers[1 - front];
    var img = back.querySelector("img");
    img.onload = function () {
      back.style.setProperty("--dx", (Math.random() * 3 - 1.5).toFixed(2) + "%");
      back.style.setProperty("--dy", (Math.random() * 3 - 1.5).toFixed(2) + "%");
      back.classList.remove("animate");
      void img.offsetWidth;
      back.classList.add("animate", "visible");
      layers[front].classList.remove("visible");
      front = 1 - front;
      setTimeout(function () {
        stage.querySelector("b").textContent = photo.course;
        stage.querySelector("span").textContent = photo.credit;
      }, FADE_MS / 2);
      schedule();
    };
    img.onerror = function () {
      console.error("Could not load " + img.src);
      schedule();
    };
    img.src = photo.src.replace("hero-", "lead-");
  }

  function schedule() {
    clearTimeout(timer);
    if (paused || !onScreen || document.hidden) return;
    timer = setTimeout(step, SHOW_MS);
  }

  function startPreview() {
    pause.hidden = false;
    pause.addEventListener("click", function () {
      paused = !paused;
      pause.textContent = paused ? "Play the preview" : "Pause the preview";
      stage.classList.toggle("is-paused", paused);
      schedule();
    });
    document.addEventListener("visibilitychange", schedule);
    new IntersectionObserver(function (entries) {
      onScreen = entries[entries.length - 1].isIntersecting;
      if (onScreen) layers[front].classList.add("animate");
      schedule();
    }, { threshold: 0.3 }).observe(stage);
  }

  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) startPreview();
})();
