(() => {
  const key = "ophelia-color-theme";
  const system = window.matchMedia("(prefers-color-scheme: dark)");
  let preference;
  let toggle;

  function applyTheme() {
    const theme = preference === "dark" || preference === "light"
      ? preference
      : (system.matches ? "dark" : "light");
    document.documentElement.dataset.theme = theme;
    if (toggle) {
      const label = theme === "dark" ? "Включить светлую тему" : "Включить тёмную тему";
      toggle.setAttribute("aria-label", label);
      toggle.title = label;
    }
  }

  try {
    preference = window.localStorage.getItem(key);
  } catch {
    // Private browsing can disable persistent storage.
  }
  applyTheme();
  system.addEventListener("change", applyTheme);
  window.addEventListener("storage", (event) => {
    if (event.key === key || event.key === null) {
      preference = event.newValue;
      applyTheme();
    }
  });
  document.addEventListener("DOMContentLoaded", () => {
    toggle = document.getElementById("theme-toggle");
    if (!toggle) return;
    applyTheme();
    toggle.addEventListener("click", () => {
      preference = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      applyTheme();
      try {
        window.localStorage.setItem(key, preference);
      } catch {
        // The current page still uses the selected theme.
      }
    });
  });
})();
