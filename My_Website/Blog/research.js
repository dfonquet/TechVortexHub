(() => {
  const content = document.querySelector(".prose");
  const toc = document.querySelector(".reading nav details");
  const narrow = matchMedia("(max-width: 900px)");
  const layout = () => { toc.open = !narrow.matches; };
  layout();
  narrow.addEventListener("change", layout);
  const links = [...toc.querySelectorAll("a")];
  const chapters = links.map(link => document.querySelector(link.hash));
  const progress = document.querySelector("progress");
  function update() {
    const { top, height } = content.getBoundingClientRect();
    progress.value = 100 * (140 - top) / Math.max(1, height - innerHeight + 140);
    const current = chapters.findLastIndex(section => section.getBoundingClientRect().top <= 145);
    links.forEach((link, i) => {
      if (i === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  update();
  if ("ResizeObserver" in window) new ResizeObserver(update).observe(content);
  document.querySelectorAll(".terminal button").forEach(button => {
    let reset;
    button.hidden = false;
    button.setAttribute("aria-live", "polite");
    button.addEventListener("click", async () => {
      const code = button.closest("figure").querySelector("code");
      clearTimeout(reset);
      try {
        await navigator.clipboard.writeText(code.textContent);
        button.textContent = "Copied!";
      } catch {
        getSelection().selectAllChildren(code);
        button.textContent = "Text selected";
      }
      reset = setTimeout(() => button.textContent = "Copy", 2200);
    });
  });
})();
