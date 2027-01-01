/* Edit mode only. Click a part of a post to change its Markdown: Cmd or Ctrl with Enter saves, Escape cancels. */
let open = null;

const changed = () => open && open.text.value !== open.old;
const sources = async page => (await fetch(`${page}sources`)).json();

function close() {
  open.form.replaceWith(open.part);
  open = null;
}

async function save() {
  const { page, at, old, text, says } = open;
  says.value = "Saving…";
  try {
    const answer = await fetch(page, { method: "POST", body: JSON.stringify({ at, old, new: text.value }) });
    if (!answer.ok) return says.value = await answer.text();
    open = null;
    location.reload();
  } catch { says.value = "Not saved: edit mode is not running."; }
}

function edit(part, page, at, old) {
  if (changed()) return open.text.focus();
  if (open) close();
  const form = document.createElement("form");
  form.className = "editor";
  form.innerHTML = `<textarea aria-label="Markdown"></textarea><div><button>Save</button><button type="button">Cancel</button><output></output></div>`;
  const text = form.querySelector("textarea");
  open = { part, form, text, page, at, old, says: form.querySelector("output") };
  text.value = old;
  text.rows = old.split("\n").length + 1;
  form.onsubmit = event => { event.preventDefault(); save(); };
  form.querySelector("[type=button]").onclick = close;
  form.onkeydown = event => {
    if (event.key === "Escape") close();
    if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) { event.preventDefault(); save(); }
  };
  part.replaceWith(form);
  text.focus({ preventScroll: true });
}

/* Lets a click on this part of the page edit part number "at" of the post at "page". */
function editable(part, page, at, old) {
  part.classList.add("editable");
  part.tabIndex = 0;
  part.onclick = event => {
    if (event.metaKey || event.ctrlKey || !getSelection().isCollapsed) return;  // following a link, or selecting text
    if (event.target.closest(".play, .swap, .gap") && event.target.closest("button, input")) return;  // playing with it
    event.preventDefault();
    edit(part, page, at, old);
  };
  part.onkeydown = event => event.key === "Enter" && event.target === part && (event.preventDefault(), edit(part, page, at, old));
}

const article = document.querySelector("article");
let note = "Edit mode: click any text to change it";
if (article) {
  const page = location.pathname, old = await sources(page), parts = [...article.children];
  if (old.length === parts.length) parts.forEach((part, at) => editable(part, page, at, old[at]));
  else note = "This post has a part that can’t be matched to its file, so edit the file itself";
}

/* On the front page: a post's date, title and summary, which are its first part, and its chart, which is its last one. */
for (const post of document.querySelectorAll(".posts > li")) {
  const page = new URL(post.querySelector(".more").href).pathname, old = await sources(page), chart = post.querySelector(".squares");
  for (const part of post.querySelectorAll(":scope > .about, :scope > a, .brief p:first-child")) editable(part, page, 0, old[0]);
  const at = old.findLastIndex(source => source.startsWith("```squares"));
  if (chart) editable(chart, page, at, old[at]);
}

document.body.insertAdjacentHTML("beforeend", `<p class="note">${note}</p>`);
addEventListener("beforeunload", event => changed() && event.preventDefault());
