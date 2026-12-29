/* Light or dark: the reader's system decides until they press the button, and then their choice is kept. */
const root = document.documentElement, system = matchMedia("(prefers-color-scheme: dark)");
const isDark = () => (root.dataset.theme ?? (system.matches ? "dark" : "light")) === "dark";

try { if (localStorage.theme) root.dataset.theme = localStorage.theme; } catch {}  // storage can be blocked

addEventListener("DOMContentLoaded", () => {
  const button = document.getElementById("theme");
  const label = () => {
    button.textContent = isDark() ? "Light" : "Dark";
    button.ariaLabel = `${button.textContent} mode`;
  };
  button.hidden = false;
  button.onclick = () => {
    root.dataset.theme = isDark() ? "light" : "dark";
    try { localStorage.theme = root.dataset.theme; } catch {}
    label();
  };
  system.onchange = label;
  label();
});
