/* Accessibility details that the theme does not cover. */
document$.subscribe(() => {
  document.querySelector(".md-search")?.setAttribute("aria-label", "Search");
  // The theme wraps wide tables in a scrolling box. Chrome and Firefox make it reachable with
  // the keyboard on their own; tabindex does the same in the other browsers.
  const update = () => document.querySelectorAll(".md-typeset__scrollwrap").forEach((box) => {
    if (box.scrollWidth > box.clientWidth) box.tabIndex = 0;
    else box.removeAttribute("tabindex");
  });
  setTimeout(update);
  addEventListener("resize", update);
});
