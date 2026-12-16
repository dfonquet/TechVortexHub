(function () {
  var header = document.querySelector(".site-header");
  var links = Array.from(document.querySelectorAll('.main-nav a[href^="#"]'));
  var sections = Array.from(document.querySelectorAll("main > section[id]"));
  var reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var scheduled = false;
  var headerHeight = 82;
  if (!header || !sections.length) return;

  function measureHeader() {
    headerHeight = Math.ceil(header.getBoundingClientRect().height);
    document.documentElement.style.setProperty("--header-height", headerHeight + "px");
    scheduleUpdate();
  }

  function updateNavigation() {
    var offset = headerHeight;
    var active = sections[0];
    sections.forEach(function (section) {
      if (section.getBoundingClientRect().top <= offset + 40) active = section;
    });
    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4) {
      active = sections[sections.length - 1];
    }
    links.forEach(function (link) {
      if (link.hash === "#" + active.id) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
    scheduled = false;
  }
  function scheduleUpdate() {
    if (!scheduled) {
      scheduled = true;
      window.requestAnimationFrame(updateNavigation);
    }
  }
  window.addEventListener("scroll", scheduleUpdate, { passive: true });
  window.addEventListener("resize", measureHeader);
  window.addEventListener("hashchange", scheduleUpdate);
  if ("ResizeObserver" in window) new ResizeObserver(measureHeader).observe(header);
  measureHeader();

  if (!reducedMotion.matches && "IntersectionObserver" in window) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-revealed");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    document.querySelectorAll("[data-reveal]").forEach(function (element) {
      observer.observe(element);
    });
  }
})();

(function () {
  const list = document.querySelector("#experience .domains");
  if (!list) return;
  const desktop = matchMedia("(min-width: 801px) and (hover: hover) and (pointer: fine)");
  const header = document.querySelector(".site-header");
  let pinned = null;
  let timer;

  function positionPanel() {
    if (!desktop.matches) return;
    const row = list.querySelector("details[open]");
    if (!row) return;
    const panel = row.querySelector(".domain-panel");
    const rect = row.getBoundingClientRect();
    const top = header.getBoundingClientRect().bottom + 14;
    const bottom = innerHeight - panel.offsetHeight - 14;
    const bounds = list.getBoundingClientRect();
    if (bounds.bottom < top || bounds.top > innerHeight) return closePanel();
    const center = Math.max(bounds.top, rect.top + (rect.height - panel.offsetHeight) / 2);
    panel.style.setProperty("--panel-top", Math.max(top, Math.min(center, bottom)) - rect.top + "px");
  }

  function closePanel() {
    clearTimeout(timer);
    pinned = null;
    const row = list.querySelector("details[open]");
    if (row) row.open = false;
  }

  function preview(row) {
    clearTimeout(timer);
    if (!row.open) {
      closePanel();
      row.open = true;
    }
    positionPanel();
  }

  function updateMode() {
    closePanel();
    list.classList.toggle("floating", desktop.matches);
  }
  updateMode();
  desktop.addEventListener("change", updateMode);
  window.addEventListener("resize", positionPanel);
  window.addEventListener("scroll", positionPanel, { passive: true });

  list.querySelectorAll("details").forEach(row => {
    const trigger = row.querySelector("summary");
    row.addEventListener("pointerenter", event => {
      if (desktop.matches && event.pointerType === "mouse") preview(row);
    });
    row.addEventListener("pointerleave", () => {
      if (desktop.matches && !pinned && !row.matches(":focus-within")) {
        timer = setTimeout(closePanel, 180);
      }
    });
    trigger.addEventListener("focus", () => {
      if (desktop.matches && trigger.matches(":focus-visible")) preview(row);
    });
    trigger.addEventListener("click", event => {
      if (!desktop.matches) return; // Native details accordion on touch and narrow screens.
      event.preventDefault();
      if (row === pinned) return closePanel();
      preview(row);
      pinned = row;
    });
    row.addEventListener("focusout", event => {
      if (desktop.matches && row.open && !row.contains(event.relatedTarget)) closePanel();
    });
  });

  document.addEventListener("click", event => {
    if (desktop.matches && !list.contains(event.target)) closePanel();
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const row = list.querySelector("details[open]");
    if (!row) return;
    if (row.contains(document.activeElement)) row.querySelector("summary").focus({ preventScroll: true });
    closePanel();
  });
})();
