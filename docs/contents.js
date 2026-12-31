/* Marks the heading being read, and closes the menu once a heading is picked from the top bar. */
const menu = document.getElementById("contents"), links = [...menu.querySelectorAll("a")];
const headings = links.map(link => document.getElementById(link.hash.slice(1)));

function mark() {
  const ended = innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
  const at = ended ? links.length - 1 : headings.findLastIndex(heading => heading.getBoundingClientRect().top < innerHeight / 4);
  links.forEach((link, number) => number === at ? link.setAttribute("aria-current", "true") : link.removeAttribute("aria-current"));
}

menu.addEventListener("click", event => event.target.closest("a") && menu.matches(":popover-open") && menu.hidePopover());
addEventListener("scroll", mark, { passive: true });
addEventListener("resize", mark);
mark();
