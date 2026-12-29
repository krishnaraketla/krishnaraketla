/* With several posts only one is unfolded: the first, and then each next one as it scrolls up to where the first began. */
const list = document.querySelector(".posts"), posts = [...list.children];
const height = part => part.getBoundingClientRect().height;
const brief = post => height(post.querySelector(".brief")), folded = post => height(post) - brief(post);
const sum = measure => posts.reduce((total, post) => total + measure(post), 0);

function unfold() {
  let past = scrollY, at = 0;
  while (at < posts.length - 1 && past >= folded(posts[at])) past -= folded(posts[at++]);
  posts.forEach((post, number) => post.classList.toggle("open", number === at));
}

/* Leaves enough page below the list for the last post to scroll up to that place too. */
function room() {
  list.style.minHeight = "";
  const below = height(document.body) - sum(height);
  list.style.minHeight = `${Math.ceil(sum(folded) + Math.max(0, innerHeight - below - folded(posts.at(-1)))) + 1}px`;
  unfold();
}

if (posts.length > 1) {
  list.classList.add("folding");
  addEventListener("scroll", unfold, { passive: true });
  addEventListener("resize", room);
  document.fonts.ready.then(room);
  room();
}
