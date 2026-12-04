(() => {
  "use strict";

  function updateVersion() {
    document.querySelectorAll("[data-shell-version]").forEach((element) => {
      element.textContent = window.MarinAppShell?.version || "unknown";
    });
  }

  document.addEventListener("marinos:shell-ready", updateVersion);
  updateVersion();

})();
