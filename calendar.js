/* One month at a time, with buttons to the months before and after that have posts. Without scripts every month is shown. */
const pages = [...document.querySelectorAll(".calendar table")], [older, newer] = document.querySelectorAll(".calendar > p button");
let at = 0;

function turn(by) {
  at += by;
  pages.forEach((page, number) => page.hidden = number !== at);
  older.disabled = at === pages.length - 1;
  newer.disabled = at === 0;
}

older.onclick = () => turn(1);
newer.onclick = () => turn(-1);
older.parentElement.hidden = pages.length < 2;
turn(0);
