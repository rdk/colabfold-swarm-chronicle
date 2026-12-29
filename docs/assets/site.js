(function() {
  var root = document.documentElement;
  var stored = null;
  try { stored = localStorage.getItem("chron_theme"); } catch (e) {}
  if (stored === "dark") root.setAttribute("data-theme", "dark");

  var themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    function syncLabel() {
      var dark = root.getAttribute("data-theme") === "dark";
      themeBtn.textContent = dark ? "Switch to newsprint edition" : "Switch to night edition";
    }
    syncLabel();
    themeBtn.addEventListener("click", function() {
      var dark = root.getAttribute("data-theme") === "dark";
      if (dark) {
        root.removeAttribute("data-theme");
        try { localStorage.setItem("chron_theme", "light"); } catch (e) {}
      } else {
        root.setAttribute("data-theme", "dark");
        try { localStorage.setItem("chron_theme", "dark"); } catch (e) {}
      }
      syncLabel();
    });
  }

  var navBtn = document.getElementById("mobile-nav-toggle");
  var sidebar = document.getElementById("sidebar");
  if (navBtn && sidebar) {
    navBtn.addEventListener("click", function() {
      sidebar.classList.toggle("open");
    });
  }

  document.querySelectorAll("[data-copy-feed]").forEach(function(btn) {
    btn.addEventListener("click", function() {
      var rel = btn.getAttribute("data-copy-feed") || "";
      var full = rel;
      try { full = new URL(rel, window.location.href).href; } catch (e) {}
      function markCopied() {
        var orig = btn.getAttribute("data-orig-label") || btn.textContent;
        btn.setAttribute("data-orig-label", orig);
        btn.textContent = "Copied";
        btn.classList.add("copied");
        setTimeout(function() {
          btn.textContent = orig;
          btn.classList.remove("copied");
        }, 1600);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(full).then(markCopied, function() {
          window.prompt("Copy feed URL:", full);
        });
      } else {
        window.prompt("Copy feed URL:", full);
      }
    });
  });

  var viewHuman = document.getElementById("view-human-btn");
  var viewAgent = document.getElementById("view-agent-btn");
  if (viewHuman && viewAgent) {
    var hNodes = document.querySelectorAll(".view-human");
    var aNodes = document.querySelectorAll(".view-agent");
    viewHuman.addEventListener("click", function() {
      viewHuman.classList.add("active");
      viewAgent.classList.remove("active");
      hNodes.forEach(function(n) { n.classList.remove("hidden"); });
      aNodes.forEach(function(n) { n.classList.add("hidden"); });
    });
    viewAgent.addEventListener("click", function() {
      viewAgent.classList.add("active");
      viewHuman.classList.remove("active");
      aNodes.forEach(function(n) { n.classList.remove("hidden"); });
      hNodes.forEach(function(n) { n.classList.add("hidden"); });
    });
  }

  function bindFilters(containerId, controls) {
    var container = document.getElementById(containerId);
    if (!container) return;
    var cards = Array.prototype.slice.call(container.querySelectorAll("[data-filter-item]"));
    var countEl = document.getElementById(containerId + "-count");
    function apply() {
      var shown = 0;
      cards.forEach(function(card) {
        var ok = true;
        if (controls.search && controls.search.value.trim()) {
          var q = controls.search.value.trim().toLowerCase();
          if ((card.getAttribute("data-text") || "").indexOf(q) === -1) ok = false;
        }
        if (controls.kind && controls.kind.value) {
          if (card.getAttribute("data-kind") !== controls.kind.value) ok = false;
        }
        if (controls.persona && controls.persona.value) {
          if (card.getAttribute("data-persona") !== controls.persona.value) ok = false;
        }
        if (controls.track && controls.track.value) {
          if (card.getAttribute("data-track") !== controls.track.value) ok = false;
        }
        if (controls.arc && controls.arc.value) {
          var arcs = (card.getAttribute("data-arcs") || "").split(",");
          if (arcs.indexOf(controls.arc.value) === -1) ok = false;
        }
        if (controls.zeroPost && controls.zeroPost.checked) {
          if (card.getAttribute("data-zero-post") !== "1") ok = false;
        }
        card.classList.toggle("hidden", !ok);
        if (ok) shown += 1;
      });
      if (countEl) countEl.textContent = shown + " of " + cards.length + " shown";
    }
    Object.keys(controls).forEach(function(k) {
      if (!controls[k]) return;
      controls[k].addEventListener("input", apply);
      controls[k].addEventListener("change", apply);
    });
    apply();
  }

  document.querySelectorAll(".cite-wrap").forEach(function(wrap) {
    function clampTip() {
      var tip = wrap.querySelector(".cite-tip");
      if (!tip) return;
      tip.style.setProperty("--tip-shift", "0px");
      var r = tip.getBoundingClientRect();
      var pad = 12;
      var shift = 0;
      if (r.left < pad) shift = pad - r.left;
      else if (r.right > window.innerWidth - pad) shift = (window.innerWidth - pad) - r.right;
      if (shift !== 0) tip.style.setProperty("--tip-shift", shift.toFixed(1) + "px");
    }
    wrap.addEventListener("mouseenter", clampTip);
    wrap.addEventListener("focusin", clampTip);
  });

  bindFilters("timeline-list", {
    search: document.getElementById("tl-search"),
    kind: document.getElementById("tl-kind"),
    track: document.getElementById("tl-track"),
    arc: document.getElementById("tl-arc")
  });
  bindFilters("actors-list", {
    search: document.getElementById("act-search"),
    kind: document.getElementById("act-kind"),
    zeroPost: document.getElementById("act-zero-post")
  });
  bindFilters("dispatch-catalog", {
    search: document.getElementById("dsp-search"),
    kind: document.getElementById("dsp-kind"),
    persona: document.getElementById("dsp-persona")
  });
})();
