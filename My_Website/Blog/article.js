// Article interactions: back-to-top button, image lightbox, and command copy behavior.
document.addEventListener("DOMContentLoaded", function () {
  const backToTopButton = document.querySelector(".back-to-top");
  const lightbox = document.querySelector("#imageLightbox");
  const lightboxImage = document.querySelector(".lightbox-image");
  const lightboxCaption = document.querySelector(".lightbox-caption");
  const lightboxClose = document.querySelector(".lightbox-close");
  const articleImages = document.querySelectorAll(".article-cover img, .article-image img");
  const copyButtons = document.querySelectorAll(".copy-command");
  const scrollAreas = document.querySelectorAll(
    ".cli-block pre, .code-panel pre, .ascii-diagram, .table-wrap, .comparison-table-wrapper, .command-list code"
  );
  let lightboxOpener = null;

  function toggleBackToTop() {
    if (!backToTopButton) return;

    backToTopButton.classList.toggle("is-visible", window.scrollY > 420);
  }

  function getImageCaption(image) {
    const figure = image.closest("figure");
    const caption = figure?.querySelector("figcaption")?.textContent;

    return caption || image.alt || "Article image";
  }

  function openLightbox(image) {
    if (!lightbox || !lightboxImage || !lightboxCaption) return;

    const caption = getImageCaption(image);

    lightboxOpener = image;
    lightboxImage.src = image.currentSrc || image.src;
    lightboxImage.alt = image.alt || caption;
    lightboxCaption.textContent = caption;

    lightbox.classList.add("is-open");
    lightbox.setAttribute("aria-hidden", "false");
    document.body.classList.add("lightbox-open");
    // The box becomes visible through a transition, and hidden elements cannot take focus.
    setTimeout(() => lightboxClose?.focus(), 50);
  }

  function closeLightbox() {
    if (!lightboxOpener) return;

    lightbox.classList.remove("is-open");
    lightbox.setAttribute("aria-hidden", "true");
    document.body.classList.remove("lightbox-open");

    lightboxImage.src = "";
    lightboxImage.alt = "";
    lightboxCaption.textContent = "";
    lightboxOpener.focus({ preventScroll: true });
    lightboxOpener = null;
  }

  function fallbackCopyText(text) {
    const textarea = document.createElement("textarea");

    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.left = "-9999px";

    document.body.appendChild(textarea);
    textarea.select();

    const copied = document.execCommand("copy");
    document.body.removeChild(textarea);

    return copied;
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }

      return fallbackCopyText(text);
    } catch (error) {
      return fallbackCopyText(text);
    }
  }

  function prepareArticleImages() {
    articleImages.forEach(function (image) {
      image.setAttribute("role", "button");
      image.setAttribute("tabindex", "0");
      image.setAttribute("title", "Open image preview");

      image.addEventListener("click", function () {
        openLightbox(image);
      });

      image.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          openLightbox(image);
        }
      });
    });
  }

  // Wide code and tables scroll sideways: make them reachable with the keyboard.
  function prepareScrollAreas() {
    scrollAreas.forEach(function (area) {
      if (area.scrollWidth > area.clientWidth) {
        area.setAttribute("tabindex", "0");
        area.setAttribute("role", "group");
        area.setAttribute("aria-label", area.querySelector("table") ? "Scrollable table" : "Scrollable code");
      } else {
        area.removeAttribute("tabindex");
        area.removeAttribute("role");
        area.removeAttribute("aria-label");
      }
    });
  }

  function prepareCopyButtons() {
    copyButtons.forEach(function (button) {
      button.setAttribute("aria-live", "polite");
      button.addEventListener("click", async function () {
        const textToCopy = button.dataset.copy;
        const originalText = button.textContent;

        if (!textToCopy) return;

        const copied = await copyText(textToCopy);

        button.textContent = copied ? "Copied" : "Error";
        button.classList.toggle("is-copied", copied);

        setTimeout(function () {
          button.textContent = originalText;
          button.classList.remove("is-copied");
        }, 1400);
      });
    });
  }

  window.addEventListener("scroll", toggleBackToTop, { passive: true });

  backToTopButton?.addEventListener("click", function () {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    window.scrollTo({
      top: 0,
      behavior: reduceMotion ? "auto" : "smooth"
    });
  });

  lightboxClose?.addEventListener("click", closeLightbox);

  lightbox?.addEventListener("click", function (event) {
    if (event.target === lightbox) {
      closeLightbox();
    }
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeLightbox();
    }

    // The close button is the only control inside the open preview.
    if (event.key === "Tab" && lightboxOpener) {
      event.preventDefault();
      lightboxClose?.focus();
    }
  });

  if (lightbox) {
    lightbox.setAttribute("role", "dialog");
    lightbox.setAttribute("aria-modal", "true");
    lightbox.setAttribute("aria-label", "Image preview");
  }

  window.addEventListener("resize", prepareScrollAreas);

  prepareArticleImages();
  prepareScrollAreas();
  prepareCopyButtons();
  toggleBackToTop();
});