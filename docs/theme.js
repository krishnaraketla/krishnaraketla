/* Dark until the reader presses the button, and then their choice is kept. */
const root = document.documentElement;
const isDark = () => root.dataset.theme !== "light";

try { if (localStorage.theme === "light" || localStorage.theme === "dark") root.dataset.theme = localStorage.theme; } catch {}  // storage can be blocked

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
  label();
});
