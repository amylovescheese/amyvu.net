(() => {
  const triggers = Array.from(document.querySelectorAll("[data-lightbox]"));
  if (!triggers.length) return;

  const modal = document.createElement("div");
  modal.className = "lightbox";
  modal.setAttribute("role", "dialog");
  modal.setAttribute("aria-modal", "true");
  modal.setAttribute("aria-label", "Image viewer");

  modal.innerHTML = `
    <button type="button" class="lightbox__close" aria-label="Close viewer">&times;</button>
    <button type="button" class="lightbox__nav lightbox__nav--prev" aria-label="Previous image">&#8592;</button>
    <div class="lightbox__frame">
      <img class="lightbox__img" src="" alt="" />
      <p class="lightbox__caption"></p>
    </div>
    <button type="button" class="lightbox__nav lightbox__nav--next" aria-label="Next image">&#8594;</button>
  `;

  document.body.appendChild(modal);

  const imgEl = modal.querySelector(".lightbox__img");
  const capEl = modal.querySelector(".lightbox__caption");
  const closeBtn = modal.querySelector(".lightbox__close");
  const prevBtn = modal.querySelector(".lightbox__nav--prev");
  const nextBtn = modal.querySelector(".lightbox__nav--next");

  let activeIndex = -1;

  function show(index) {
    activeIndex = (index + triggers.length) % triggers.length;
    const item = triggers[activeIndex];
    const thumb = item.querySelector("img");
    imgEl.src = item.dataset.lightbox;
    imgEl.alt = thumb ? thumb.alt : "";
    const caption = item.dataset.caption || "";
    capEl.textContent = caption;
    capEl.style.display = caption ? "block" : "none";

    const multi = triggers.length > 1;
    prevBtn.style.display = multi ? "" : "none";
    nextBtn.style.display = multi ? "" : "none";
  }

  function open(index) {
    show(index);
    modal.classList.add("is-open");
    document.body.style.overflow = "hidden";
    closeBtn.focus();
  }

  function close() {
    modal.classList.remove("is-open");
    document.body.style.overflow = "";
    if (activeIndex >= 0 && triggers[activeIndex]) {
      triggers[activeIndex].focus();
    }
  }

  triggers.forEach((btn, idx) => {
    btn.addEventListener("click", () => open(idx));
  });

  closeBtn.addEventListener("click", close);
  prevBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    show(activeIndex - 1);
  });
  nextBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    show(activeIndex + 1);
  });

  modal.addEventListener("click", (e) => {
    if (e.target === modal) close();
  });

  document.addEventListener("keydown", (e) => {
    if (!modal.classList.contains("is-open")) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft" && triggers.length > 1) show(activeIndex - 1);
    if (e.key === "ArrowRight" && triggers.length > 1) show(activeIndex + 1);
  });
})();
