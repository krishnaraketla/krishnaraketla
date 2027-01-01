/* Marks the heading being read, keeps that mark in view, and closes the menu once a heading is picked from the top bar. */
const menu = document.getElementById("contents"), links = [...menu.querySelectorAll("a")];
const headings = links.map(link => document.getElementById(link.hash.slice(1)));
const above = menu.insertBefore(Object.assign(document.createElement("span"), { className: "more-cue more-above" }), menu.firstChild);
const below = menu.appendChild(Object.assign(document.createElement("span"), { className: "more-cue more-below" }));
above.setAttribute("aria-hidden", "true");
below.setAttribute("aria-hidden", "true");
let marked = -1;

function more() {
  const canScroll = menu.clientHeight > 0;
  menu.classList.toggle("more-above", canScroll && menu.scrollTop > 2);
  menu.classList.toggle("more-below", canScroll && menu.scrollTop + menu.clientHeight < menu.scrollHeight - 2);
}

function fitMenu() {
  if (!menu.getClientRects().length) {
    menu.style.maxHeight = "";
    more();
    return;
  }
  const top = Math.max(menu.getBoundingClientRect().top, 0);
  menu.style.maxHeight = `${Math.max(160, innerHeight - top - 16)}px`;
  more();
}

function keepVisible(link) {
  if (!menu.clientHeight) return;
  const topPad = menu.classList.contains("more-above") ? 36 : 8;
  const bottomPad = menu.classList.contains("more-below") ? 36 : 8;
  const box = menu.getBoundingClientRect(), item = link.getBoundingClientRect();
  if (item.top < box.top + topPad) menu.scrollTop -= box.top + topPad - item.top;
  else if (item.bottom > box.bottom - bottomPad) menu.scrollTop += item.bottom - (box.bottom - bottomPad);
  more();
}

function mark() {
  const ended = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
  const at = ended ? links.length - 1 : headings.findLastIndex(heading => heading.getBoundingClientRect().top < innerHeight / 4);
  if (at === marked) return;
  marked = at;
  links.forEach((link, number) => number === at ? link.setAttribute("aria-current", "true") : link.removeAttribute("aria-current"));
  if (at >= 0) keepVisible(links[at]);
}

menu.addEventListener("click", event => event.target.closest("a") && menu.matches(":popover-open") && menu.hidePopover());
menu.addEventListener("scroll", more, { passive: true });
menu.addEventListener("toggle", () => { fitMenu(); if (marked >= 0) keepVisible(links[marked]); more(); });
addEventListener("scroll", () => { fitMenu(); mark(); }, { passive: true });
addEventListener("resize", () => { marked = -1; fitMenu(); mark(); });
fitMenu();
mark();
more();
