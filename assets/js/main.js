/* Small enhancements; the site works without JavaScript. */
(function () {
  "use strict";

  var header = document.getElementById("site-header");
  var nav = document.getElementById("site-nav");
  var toggle = document.querySelector(".nav-toggle");

  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 4);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  function setMenu(open) {
    if (!toggle || !nav) return;
    toggle.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("is-open", open);
    document.body.classList.toggle("nav-open", open);
  }
  if (toggle) {
    toggle.addEventListener("click", function () {
      setMenu(toggle.getAttribute("aria-expanded") !== "true");
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") setMenu(false);
  });

  /* Horizontal bands: arrow buttons and drag-to-scroll with a mouse */
  document.querySelectorAll(".band").forEach(function (band) {
    var buttons = document.querySelectorAll('.band-btn[data-band="' + band.id + '"]');
    function update() {
      var max = band.scrollWidth - band.clientWidth - 1;
      buttons.forEach(function (b) {
        b.hidden = max <= 0;
        b.disabled = b.dataset.dir === "-1" ? band.scrollLeft <= 0 : band.scrollLeft >= max;
      });
    }
    buttons.forEach(function (b) {
      b.addEventListener("click", function () {
        band.scrollBy({ left: Number(b.dataset.dir) * band.clientWidth * 0.8 });
      });
    });
    band.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();

    var startX = 0, startScroll = 0, moved = false, down = false;
    band.addEventListener("pointerdown", function (e) {
      if (e.pointerType !== "mouse" || e.button !== 0) return;
      down = true; moved = false; startX = e.clientX; startScroll = band.scrollLeft;
    });
    band.addEventListener("pointermove", function (e) {
      if (!down) return;
      var dx = e.clientX - startX;
      if (!moved && Math.abs(dx) > 5) { moved = true; band.classList.add("is-dragging"); band.setPointerCapture(e.pointerId); }
      if (moved) band.scrollLeft = startScroll - dx;
    });
    function end() { down = false; band.classList.remove("is-dragging"); }
    band.addEventListener("pointerup", end);
    band.addEventListener("pointercancel", end);
    /* A drag should not also follow the link under the pointer */
    band.addEventListener("click", function (e) {
      if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; }
    }, true);
  });

  /* Wide tables scroll horizontally on small screens */
  document.querySelectorAll(".prose table").forEach(function (t) {
    var w = document.createElement("div");
    w.className = "table-wrap";
    t.parentNode.insertBefore(w, t);
    w.appendChild(t);
  });
})();
