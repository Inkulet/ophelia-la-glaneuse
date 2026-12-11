(() => {
  const dialog = document.getElementById("work-dialog");
  if (typeof dialog?.showModal !== "function" || !Array.isArray(window.PORTFOLIO_WORKS)) return;
  const works = new Map(window.PORTFOLIO_WORKS.map(work => [String(work.id), work]));
  const links = new Map();
  const main = document.querySelector("main");
  for (const link of main.querySelectorAll(".work-grid a[data-work]")) {
    if (!works.has(link.dataset.work)) continue;
    links.set(link.dataset.work, link);
    link.href = "#work-" + encodeURIComponent(link.dataset.work);
    link.setAttribute("aria-haspopup", "dialog");
  }

  const fields = Object.fromEntries([...dialog.querySelectorAll("[data-field]")]
    .map(element => [element.dataset.field, element]));
  const closeButton = dialog.querySelector("[data-close]");
  let currentId = null;
  let origin = null;
  let oldOverflow = "";
  let closing = false;

  function populate(work) {
    for (const name of ["title", "date", "place", "description", "photoCaption"]) {
      fields[name].textContent = work[name] || "";
    }
    fields.category.textContent = links.get(work.id).querySelector(".work-category").textContent;
    fields.photo.src = work.photo;
    fields.photo.alt = work.photoAlt || "";
    fields.source.href = work.source;
    fields.source.textContent = work.sourceLabel || "Открыть публикацию";
    fields.photoSource.hidden = !work.photoSource;
    if (work.photoSource) fields.photoSource.href = work.photoSource;
    else fields.photoSource.removeAttribute("href");
    const additional = (work.extraSources || []).map(source => {
      const link = document.createElement("a");
      link.href = source.url;
      link.textContent = source.title;
      return link;
    });
    fields.extraSources.replaceChildren(...additional);
  }

  function syncDialog() {
    let id = null;
    if (location.hash.startsWith("#work-")) {
      try { id = decodeURIComponent(location.hash.slice(6)); } catch { /* Invalid fragment. */ }
    }
    const work = works.get(id);
    if (work && !links.has(id)) {
      const page = work.category === "Проекты" ? "projects.html" : "index.html";
      if (!location.pathname.endsWith("/" + page) &&
          !(page === "index.html" && location.pathname.endsWith("/"))) {
        location.replace(page + location.hash);
        return;
      }
    }
    if (work && links.has(id)) {
      if (currentId === id && dialog.open) return;
      currentId = id;
      populate(work);
      if (!dialog.open) {
        oldOverflow = document.documentElement.style.overflow;
        document.documentElement.style.overflow = "hidden";
        dialog.showModal();
      }
      dialog.scrollTop = 0;
      closeButton.focus({ preventScroll: true });
      return;
    }

    if (!dialog.open) return;
    const link = origin || links.get(currentId);
    const fromCard = Boolean(origin);
    currentId = null;
    origin = null;
    closing = false;
    dialog.close();
    document.documentElement.style.overflow = oldOverflow;
    if (!link) return;
    // Let fragment navigation finish before restoring keyboard focus.
    setTimeout(() => {
      if (!dialog.open) link.focus({ preventScroll: fromCard });
    }, 0);
  }

  main.addEventListener("click", event => {
    const link = event.target.closest("a[data-work]");
    if (!link || !links.has(link.dataset.work) || event.button !== 0 ||
        event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    origin = link;
    history.pushState({ workDialog: link.dataset.work }, "", link.hash);
    syncDialog();
  });

  function requestClose() {
    if (closing || !dialog.open) return;
    if (history.state?.workDialog === currentId) {
      closing = true;
      history.back();
    } else {
      const section = links.get(currentId).closest("section");
      history.replaceState(history.state, "", "#" + section.id);
      syncDialog();
    }
  }

  closeButton.addEventListener("click", requestClose);
  dialog.addEventListener("cancel", event => {
    event.preventDefault();
    requestClose();
  });
  dialog.addEventListener("click", event => {
    if (event.target === dialog) requestClose();
  });
  window.addEventListener("hashchange", syncDialog);
  window.addEventListener("popstate", syncDialog);
  syncDialog();
})();
