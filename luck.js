/* A made-up agent takes a test again and again, and each run leaves a dot at its score. */
for (const luck of document.querySelectorAll(".luck")) {
  const MOST = 60, STEP = 2.5;  // runs that fit in the plot, and how wide a pile of dots is, in points of score
  const sizes = [...luck.querySelectorAll("[value]")], plot = luck.querySelector(".plot"), says = luck.querySelector(".reply");
  let tests, scores;

  function start(size) {
    press(sizes, size);
    [tests, scores] = [Number(size.value), []];
    plot.querySelectorAll("i").forEach(dot => dot.remove());
    says.textContent = `It gets each test right ${luck.dataset.share}% of the time. Nothing about it changes between runs.`;
  }

  function run() {
    const passed = Array.from({ length: tests }, () => Math.random() * 100 < luck.dataset.share).filter(Boolean).length;
    const score = 100 * passed / tests, place = Math.round(score / STEP), dot = document.createElement("i");
    dot.style.left = `${place * STEP}%`;
    dot.style.setProperty("--up", scores.filter(other => Math.round(other / STEP) === place).length);
    plot.append(dot);
    scores.push(score);
    says.textContent = `This run passed ${passed} of ${tests}, or ${Math.round(score)}%.` +
      (scores.length > 1 ? ` Over ${scores.length} runs it has scored from ${Math.round(Math.min(...scores))}% to ${Math.round(Math.max(...scores))}%.` : "");
  }

  const runs = times => () => {
    if (scores.length + times > MOST) start(sizes.find(size => size.ariaPressed === "true"));
    for (let time = 0; time < times; time++) run();
  };
  sizes.forEach(size => size.onclick = () => start(size));
  luck.querySelector(".once").onclick = runs(1);
  luck.querySelector(".many").onclick = runs(20);
  start(sizes[0]);
}
