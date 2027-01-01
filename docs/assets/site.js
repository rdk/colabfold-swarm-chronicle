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

  var isTouch = window.matchMedia && window.matchMedia("(hover: none)").matches;
  var wraps = Array.prototype.slice.call(document.querySelectorAll(".cite-wrap"));
  function positionTip(wrap) {
    var tip = wrap.querySelector(".cite-tip");
    if (!tip) return;
    tip.style.setProperty("--tip-shift", "0px");
    tip.classList.remove("tip-below");
    var r = tip.getBoundingClientRect();
    var pad = 12;
    if (r.top < pad) {
      tip.classList.add("tip-below");
      r = tip.getBoundingClientRect();
    }
    var shift = 0;
    if (r.left < pad) shift = pad - r.left;
    else if (r.right > window.innerWidth - pad) shift = (window.innerWidth - pad) - r.right;
    if (shift !== 0) tip.style.setProperty("--tip-shift", shift.toFixed(1) + "px");
  }
  function closeAllTips() {
    wraps.forEach(function(w) { w.classList.remove("tip-open"); });
  }
  wraps.forEach(function(wrap) {
    wrap.addEventListener("mouseenter", function() {
      wrap.classList.remove("tip-dismissed");
      positionTip(wrap);
    });
    wrap.addEventListener("mouseleave", function() {
      wrap.classList.remove("tip-dismissed");
    });
    wrap.addEventListener("focusin", function() {
      wrap.classList.remove("tip-dismissed");
      positionTip(wrap);
    });
    wrap.addEventListener("focusout", function() {
      wrap.classList.remove("tip-dismissed");
    });
    if (isTouch) {
      var trig = wrap.querySelector("a, span[tabindex]");
      if (trig) {
        trig.addEventListener("click", function(ev) {
          if (!wrap.classList.contains("tip-open")) {
            ev.preventDefault();
            closeAllTips();
            wrap.classList.remove("tip-dismissed");
            wrap.classList.add("tip-open");
            positionTip(wrap);
          }
        });
      }
    }
  });
  document.addEventListener("keydown", function(ev) {
    if (ev.key === "Escape") {
      wraps.forEach(function(w) {
        if (w.matches(":hover") || w.matches(":focus-within") || w.classList.contains("tip-open")) {
          w.classList.add("tip-dismissed");
          w.classList.remove("tip-open");
        }
      });
    }
  });
  if (isTouch) {
    document.addEventListener("click", function(ev) {
      if (!ev.target.closest || !ev.target.closest(".cite-wrap")) closeAllTips();
    });
  }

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
  (function applyQueryFilters() {
    if (typeof URLSearchParams === "undefined") return;
    var params = new URLSearchParams(window.location.search || "");
    var dspKind = document.getElementById("dsp-kind");
    var qKind = params.get("kind");
    if (dspKind && qKind) {
      for (var i = 0; i < dspKind.options.length; i += 1) {
        if (dspKind.options[i].value === qKind) {
          dspKind.value = qKind;
          break;
        }
      }
    }
    var dspPersona = document.getElementById("dsp-persona");
    var qPersona = params.get("persona");
    if (dspPersona && qPersona) {
      for (var j = 0; j < dspPersona.options.length; j += 1) {
        if (dspPersona.options[j].value === qPersona) {
          dspPersona.value = qPersona;
          break;
        }
      }
    }
  })();
  bindFilters("dispatch-catalog", {
    search: document.getElementById("dsp-search"),
    kind: document.getElementById("dsp-kind"),
    persona: document.getElementById("dsp-persona")
  });
  function openTargetedActor(shouldScroll) {
    var rawHash = window.location.hash || "";
    if (!rawHash || rawHash.indexOf("#agent:") !== 0) return;
    var targetId = rawHash.slice(1);
    try { targetId = decodeURIComponent(targetId); } catch (e) {}
    var target = document.getElementById(targetId);
    if (!target || !target.classList.contains("record-card")) return;
    document.querySelectorAll(".record-card.actor-targeted").forEach(function(el) {
      el.classList.remove("actor-targeted");
    });
    target.classList.remove("hidden");
    target.classList.add("actor-targeted");
    var det = target.querySelector("details.actor-dossier");
    if (det) det.open = true;
    if (shouldScroll) {
      target.scrollIntoView({ block: "start" });
    }
  }
  function openTargetedDetails(shouldScroll) {
    var rawHash = window.location.hash || "";
    if (!rawHash || rawHash.length < 2) return;
    var targetId = rawHash.slice(1);
    try { targetId = decodeURIComponent(targetId); } catch (e) {}
    var target = document.getElementById(targetId);
    if (!target || target.tagName !== "DETAILS") return;
    target.open = true;
    if (shouldScroll) {
      target.scrollIntoView({ block: "start" });
    }
  }
  openTargetedActor(false);
  openTargetedDetails(false);
  window.addEventListener("hashchange", function() {
    openTargetedActor(true);
    openTargetedDetails(true);
  });
})();
