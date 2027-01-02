(function() {
  var root = document.documentElement;
  var stored = null;
  try { stored = localStorage.getItem("chron_theme"); } catch (e) {}
  if (stored === "dark") root.setAttribute("data-theme", "dark");

  var themeBtn = document.getElementById("theme-toggle");
  var mobileThemeBtn = document.getElementById("mobile-theme-toggle");
  function syncThemeLabels() {
    var dark = root.getAttribute("data-theme") === "dark";
    if (themeBtn) themeBtn.textContent = dark ? "Switch to newsprint edition" : "Switch to night edition";
    if (mobileThemeBtn) mobileThemeBtn.textContent = dark ? "Light" : "Night";
  }
  function toggleTheme() {
    var dark = root.getAttribute("data-theme") === "dark";
    if (dark) {
      root.removeAttribute("data-theme");
      try { localStorage.setItem("chron_theme", "light"); } catch (e) {}
    } else {
      root.setAttribute("data-theme", "dark");
      try { localStorage.setItem("chron_theme", "dark"); } catch (e) {}
    }
    syncThemeLabels();
  }
  syncThemeLabels();
  if (themeBtn) themeBtn.addEventListener("click", toggleTheme);
  if (mobileThemeBtn) mobileThemeBtn.addEventListener("click", toggleTheme);

  var navBtn = document.getElementById("mobile-nav-toggle");
  var sidebar = document.getElementById("sidebar");
  if (navBtn && sidebar) {
    navBtn.addEventListener("click", function() {
      var isOpen = sidebar.classList.toggle("open");
      navBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
    sidebar.querySelectorAll("a").forEach(function(a) {
      a.addEventListener("click", function() {
        if (sidebar.classList.contains("open")) {
          sidebar.classList.remove("open");
          navBtn.setAttribute("aria-expanded", "false");
        }
      });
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
  var wraps = Array.prototype.slice.call(document.querySelectorAll(".cite-wrap, .time-wrap"));
  function positionTip(wrap) {
    var tip = wrap.querySelector(".cite-tip, .time-tip");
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

  // Global viewer local-time formatting & rich tooltips
  var tzMode = "local";
  try {
    var storedTz = localStorage.getItem("chron_tz");
    if (storedTz === "utc" || storedTz === "local") tzMode = storedTz;
  } catch (e) {}
  var hasIntl = typeof Intl !== "undefined" && typeof Intl.DateTimeFormat === "function";
  var hasRtf = typeof Intl !== "undefined" && typeof Intl.RelativeTimeFormat === "function";
  var rtf = hasRtf ? new Intl.RelativeTimeFormat(undefined, { numeric: "auto" }) : null;
  var fmtFullLocal = hasIntl ? new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit", hour12: false, timeZoneName: "short" }) : null;
  var fmtShortLocal = hasIntl ? new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", hour12: false, timeZoneName: "short" }) : null;
  var fmtDateLocal = hasIntl ? new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric" }) : null;
  var fmtTipLocal = hasIntl ? new Intl.DateTimeFormat(undefined, { weekday: "short", month: "short", day: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit", hour12: false, timeZoneName: "short" }) : null;
  var tzBtn = document.getElementById("tz-toggle");

  function getShortTz(d) {
    if (!hasIntl) return "local";
    try {
      var parts = fmtShortLocal.formatToParts(d);
      for (var i = 0; i < parts.length; i += 1) {
        if (parts[i].type === "timeZoneName") return parts[i].value;
      }
    } catch (e) {}
    return "local";
  }

  function formatUtcOffset(d) {
    var offMin = -d.getTimezoneOffset();
    if (offMin === 0) return "UTC+0";
    var sign = offMin > 0 ? "+" : "-";
    var abs = Math.abs(offMin);
    var hh = Math.floor(abs / 60);
    var mm = abs % 60;
    return "UTC" + sign + hh + (mm ? ":" + (mm < 10 ? "0" : "") + mm : "");
  }

  function formatRelative(d, nowMs) {
    var diffSec = Math.round((d.getTime() - nowMs) / 1000);
    var absSec = Math.abs(diffSec);
    if (absSec < 45) return diffSec <= 0 ? "just now" : "in a moment";
    var unit = "second", val = diffSec;
    if (absSec < 3600) { unit = "minute"; val = Math.round(diffSec / 60); }
    else if (absSec < 86400) { unit = "hour"; val = Math.round(diffSec / 3600); }
    else if (absSec < 86400 * 30) { unit = "day"; val = Math.round(diffSec / 86400); }
    else if (absSec < 86400 * 365) { unit = "month"; val = Math.round(diffSec / (86400 * 30)); }
    else { unit = "year"; val = Math.round(diffSec / (86400 * 365)); }
    if (rtf) {
      try { return rtf.format(val, unit); } catch (e) {}
    }
    var n = Math.abs(val);
    var word = unit + (n === 1 ? "" : "s");
    return val <= 0 ? (n + " " + word + " ago") : ("in " + n + " " + word);
  }

  function formatLocalText(d, kind) {
    if (!hasIntl) return d.toUTCString();
    try {
      if (kind === "short") return fmtShortLocal.format(d);
      if (kind === "date") return fmtDateLocal.format(d);
      return fmtFullLocal.format(d);
    } catch (e) {
      return d.toUTCString();
    }
  }

  function updateOneTimeWrap(w, nowMs) {
    var iso = w.getAttribute("data-iso");
    if (!iso) return;
    var d = new Date(iso);
    if (isNaN(d.getTime())) return;
    var kind = w.getAttribute("data-time-fmt") || "full";
    var utcLabel = w.getAttribute("data-utc") || iso;
    var tEl = w.querySelector("time");
    if (tEl) {
      if (!tEl.getAttribute("data-utc-orig")) tEl.setAttribute("data-utc-orig", tEl.textContent || utcLabel);
      tEl.textContent = (tzMode === "utc") ? tEl.getAttribute("data-utc-orig") : formatLocalText(d, kind);
    }
    var relEl = w.querySelector(".time-tip-rel");
    var rowEl = w.querySelector(".time-tip-row");
    var utcEl = w.querySelector(".time-tip-utc");
    if (relEl) relEl.textContent = formatRelative(d, nowMs);
    if (rowEl) {
      var localFull = fmtTipLocal ? fmtTipLocal.format(d) : d.toString();
      rowEl.textContent = "Local: " + localFull + " (" + formatUtcOffset(d) + ")";
    }
    if (utcEl) utcEl.textContent = "UTC: " + utcLabel + " · " + iso;
  }

  var timeWraps = Array.prototype.slice.call(document.querySelectorAll(".time-wrap[data-iso]"));
  var citeIsoDetails = Array.prototype.slice.call(document.querySelectorAll(".cite-tip-detail[data-iso]"));

  function refreshTimes() {
    var nowMs = Date.now();
    for (var i = 0; i < timeWraps.length; i += 1) {
      updateOneTimeWrap(timeWraps[i], nowMs);
    }
    for (var j = 0; j < citeIsoDetails.length; j += 1) {
      var det = citeIsoDetails[j];
      var ciso = det.getAttribute("data-iso");
      if (!ciso) continue;
      var cd = new Date(ciso);
      if (isNaN(cd.getTime())) continue;
      if (!det.getAttribute("data-utc-orig")) det.setAttribute("data-utc-orig", det.textContent || ciso);
      var rel = formatRelative(cd, nowMs);
      var ltxt = formatLocalText(cd, "full");
      det.textContent = (tzMode === "utc")
        ? (det.getAttribute("data-utc-orig") + " · " + rel)
        : (ltxt + " · " + rel + " (" + det.getAttribute("data-utc-orig") + ")");
    }
    if (tzBtn) {
      tzBtn.textContent = (tzMode === "utc")
        ? "Time: UTC"
        : ("Time: Local (" + getShortTz(new Date()) + ")");
    }
  }

  if (tzBtn) {
    tzBtn.addEventListener("click", function() {
      tzMode = (tzMode === "local") ? "utc" : "local";
      try { localStorage.setItem("chron_tz", tzMode); } catch (e) {}
      refreshTimes();
    });
  }
  refreshTimes();
  if (timeWraps.length || citeIsoDetails.length) {
    setInterval(refreshTimes, 60000);
  }

  wraps.forEach(function(wrap) {
    wrap.addEventListener("mouseenter", function() {
      wrap.classList.remove("tip-dismissed");
      if (wrap.classList.contains("time-wrap")) updateOneTimeWrap(wrap, Date.now());
      positionTip(wrap);
    });
    wrap.addEventListener("mouseleave", function() {
      wrap.classList.remove("tip-dismissed");
    });
    wrap.addEventListener("focusin", function() {
      wrap.classList.remove("tip-dismissed");
      if (wrap.classList.contains("time-wrap")) updateOneTimeWrap(wrap, Date.now());
      positionTip(wrap);
    });
    wrap.addEventListener("focusout", function() {
      wrap.classList.remove("tip-dismissed");
    });
    if (isTouch) {
      var trig = wrap.classList.contains("time-wrap") ? wrap : wrap.querySelector("a, span[tabindex]");
      if (trig) {
        trig.addEventListener("click", function(ev) {
          if (!wrap.classList.contains("tip-open")) {
            if (!wrap.classList.contains("time-wrap")) ev.preventDefault();
            closeAllTips();
            wrap.classList.remove("tip-dismissed");
            if (wrap.classList.contains("time-wrap")) updateOneTimeWrap(wrap, Date.now());
            wrap.classList.add("tip-open");
            positionTip(wrap);
          }
        });
      }
    }
  });
  document.addEventListener("keydown", function(ev) {
    if (ev.key === "Escape") {
      if (sidebar && sidebar.classList.contains("open") && navBtn) {
        sidebar.classList.remove("open");
        navBtn.setAttribute("aria-expanded", "false");
      }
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
      if (!ev.target.closest || !ev.target.closest(".cite-wrap, .time-wrap")) closeAllTips();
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
      if (qKind === "interview") {
        var ivNav = document.querySelector('.sidebar a[href$="dispatches.html?kind=interview"]');
        var dspNav = document.querySelector('.sidebar a[href$="dispatches.html"]');
        if (ivNav) {
          if (dspNav) dspNav.classList.remove("active");
          ivNav.classList.add("active");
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
