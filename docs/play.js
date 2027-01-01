/* The parts of a post a reader can play with. play.py writes them. */
const all = (part, inside = document) => [...inside.querySelectorAll(part)];
const press = (buttons, one) => buttons.forEach(button => button.ariaPressed = button === one);

/* A button with two names, which goes back and forth between two states. */
function turns(button, turn) {
  const names = [button.textContent, button.dataset.back];
  let on = false;
  button.onclick = () => { on = !on; button.textContent = names[+on]; turn(on); };
}

for (const ask of all(".ask")) {
  const picks = all("button", ask), replies = all(".reply p", ask);
  picks.forEach((pick, at) => pick.onclick = () => {
    press(picks, pick);
    ask.classList.add("answered");
    replies.forEach((reply, number) => reply.hidden = number !== at);
  });
}

for (const jobs of all(".jobs")) {
  const tabs = all(".picks button", jobs), panels = all(":scope > div", jobs);
  tabs.forEach((tab, at) => tab.onclick = () => { press(tabs, tab); panels.forEach((panel, number) => panel.hidden = number !== at); });
}

for (const sources of all(".sources")) {
  const tabs = all(".picks button", sources), panels = all(".job", sources);
  tabs.forEach((tab, at) => tab.onclick = () => { press(tabs, tab); panels.forEach((panel, number) => panel.hidden = number !== at); });
}

for (const swap of all(".swap")) {
  const [before, after] = all("figure", swap), was = all("i", before);
  all("i", after).forEach((mark, at) => mark.classList.toggle("picked", mark.className !== was[at].className));
  after.hidden = true;
  turns(swap.querySelector("button"), on => { before.hidden = on; after.hidden = !on; });
}

for (const gap of all(".gap")) {
  const figure = gap.previousElementSibling, [can, cannot] = all("tbody tr", figure).map(row => all("i", row)), says = gap.querySelector("output");
  const picked = cannot.filter((mark, at) => mark.matches(".won0") && can[at].matches(".won3"));
  picked.forEach(mark => mark.classList.add("picked"));
  const most = all("tbody tr:nth-child(2) td", figure).map(cell => [all(".picked", cell).length, cell.querySelector("small").textContent]).sort((a, b) => b[0] - a[0])[0];
  turns(gap.querySelector("button"), on => {
    figure.classList.toggle("picking", on);
    says.value = on ? `${picked.length} tests, and ${most[0]} of them are ${most[1]}.` : "";
  });
}

/* Finds what Gandalf's search finds: messages with exactly these words, in this order. */
for (const search of all(".search")) {
  const box = search.querySelector("input"), says = search.querySelector(".reply"), found = search.querySelector(".found"), pile = all("li", search);
  const look = () => {
    const words = box.value.trim().toLowerCase(), hits = pile.filter(message => words && message.textContent.toLowerCase().includes(words));
    pile.forEach(message => message.hidden = !hits.includes(message));
    found.hidden = !hits.some(message => "goal" in message.dataset);
    says.textContent = !words ? `${pile.length} of my messages are in here.` : !hits.length ? "Nothing in your chats matches."
      : found.hidden ? "That found something, but it doesn’t name the animal." : "";
  };
  all("button", search).forEach(chip => chip.onclick = () => { box.value = chip.textContent; look(); });
  box.oninput = look;
  look();
}
