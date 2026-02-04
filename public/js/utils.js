function setTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("theme", theme);
}

function initTheme() {
  const saved = localStorage.getItem("theme") || "light";
  setTheme(saved);
  document.querySelectorAll(".theme-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.theme === saved);
    btn.addEventListener("click", () => {
      setTheme(btn.dataset.theme);
      document.querySelectorAll(".theme-btn").forEach((b) => {
        b.classList.toggle("active", b === btn);
      });
    });
  });
}

function initModals() {
  document.querySelectorAll("[data-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = btn.dataset.modal;
      document.getElementById(id).classList.remove("active");
    });
  });

  const settingsBtn = document.getElementById("settingsBtn");
  if (settingsBtn) {
    settingsBtn.addEventListener("click", () => {
      document.getElementById("settingsModal").classList.add("active");
    });
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initModals();
});
