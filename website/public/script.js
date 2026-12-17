const find = (selector) => document.querySelector(selector);
const menu = find("#menu");
function setMenu(open) {
  menu.setAttribute("aria-expanded", open);
  find("nav").classList.toggle("open", open);
}
menu.onclick = () => setMenu(menu.getAttribute("aria-expanded") !== "true");
find("nav").onclick = () => setMenu(false);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") setMenu(false);
});

const copy = find("#copy");
copy.onclick = async () => {
  const code = find("code");
  try {
    await navigator.clipboard.writeText(code.innerText);
    copy.textContent = "Copied!";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(code);
    const selection = getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    copy.textContent = "Copy selected text manually";
  }
  setTimeout(() => (copy.textContent = "Copy"), 3000);
};

document.querySelectorAll("details").forEach((item, i) => {
  item.ontoggle = () => {
    if (item.open)
      find(".dial").style.setProperty("--angle", 45 + i * 60 + "deg");
  };
});

const fleet = find("#fleet");
if (fleet) {
  const stage = find(".stage");
  const buttons = [...document.querySelectorAll(".controls button")];
  const ships = [...document.querySelectorAll(".ship")];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const captions = [
    find("#caption").textContent,
    "Lint, types and tests run on every PR. In this example, PR 03 fails a test.",
    "PR 03 stays on hold for verification. The other four can proceed to individual merge checks.",
  ];
  // Positions within the flight area, ordered back to front.
  const paths = [
    [
      [11, 12, 0.55],
      [21, 9, 0.65],
      [74, 9, 0.53],
    ],
    [
      [40, 27, 0.72],
      [72, 23, 0.78],
      [79, 33, 0.78],
    ],
    [
      [20, 48, 1.05],
      [26, 47, 0.94],
      [19, 54, 0.83],
    ],
    [
      [48, 67, 0.8],
      [71, 66, 0.71],
      [78, 60, 0.76],
    ],
    [
      [13, 81, 0.55],
      [24, 86, 0.58],
      [68, 86, 0.62],
    ],
  ];
  let active = -1;
  function draw(t) {
    const step = Math.round(t);
    if (active !== step) {
      active = step;
      buttons.forEach((button, i) =>
        button.setAttribute("aria-pressed", i === step),
      );
      find("#caption").textContent = captions[step];
      ships.forEach((ship, i) => {
        ship.classList.toggle("held", i === 2 && step > 0);
        ship.querySelector("span").textContent =
          "PR 0" +
          (i + 1) +
          (step === 0
            ? ""
            : i === 2
              ? " / HOLD"
              : step === 1
                ? " / PASS"
                : " / REVIEW");
      });
    }
    find(".night").style.setProperty(
      "--y",
      (motion.matches ? 0 : 5 - t * 5) + "%",
    );
    ships.forEach((ship, i) => {
      const a = t < 1 ? 0 : 1;
      const u = t - a;
      const [x, y, s] = paths[i][a].map(
        (v, j) => v + (paths[i][a + 1][j] - v) * u,
      );
      ship.style.left = x + "%";
      ship.style.top = y + "%";
      ship.style.transform = "translate(-50%,-50%)";
      ship.style.setProperty("--scale", s);
      ship.style.setProperty(
        "--depth",
        motion.matches ? "0px" : Math.sin(t * Math.PI) * (i - 2) * 9 + "px",
      );
    });
  }
  function update() {
    if (motion.matches) {
      find(".sky").style.removeProperty("--drift");
      draw(Math.max(0, active));
      return;
    }
    const range = fleet.offsetHeight - stage.offsetHeight;
    const delta =
      find("header").offsetHeight - fleet.getBoundingClientRect().top;
    draw(Math.max(0, Math.min(2, (delta / range) * 2)));
    find(".sky").style.setProperty(
      "--drift",
      Math.max(0, Math.min(100, scrollY * 0.16)) + "px",
    );
  }
  buttons.forEach(
    (button, i) =>
      (button.onclick = () => {
        if (motion.matches) draw(i);
        else
          scrollTo({
            top:
              fleet.offsetTop -
              find("header").offsetHeight +
              (i * (fleet.offsetHeight - stage.offsetHeight)) / 2,
            behavior: "smooth",
          });
      }),
  );
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  motion.onchange = update;
  update();
}
