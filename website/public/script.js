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
const task = find("#task");
const link = find("#connect code");
const repo = link.textContent.trim();
const intro = `Use Handover (${repo}) to independently verify the answer in my current project.`;
let resetCopy;
function updateMessage() {
  clearTimeout(resetCopy);
  const question = task.value.trim();
  link.textContent = question ? intro + "\n" + question : repo;
  copy.textContent = question ? "Copy message" : "Copy link";
}
task.addEventListener("input", updateMessage);
updateMessage();
copy.onclick = async () => {
  try {
    await navigator.clipboard.writeText(link.textContent);
    copy.textContent = "Copied!";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(link);
    const selection = getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    copy.textContent = "Copy selected text";
  }
  clearTimeout(resetCopy);
  resetCopy = setTimeout(updateMessage, 3000);
};

document.querySelectorAll("#discovery details").forEach((item, i) => {
  item.ontoggle = () => {
    if (item.open)
      find(".dial").style.setProperty("--angle", 45 + i * 60 + "deg");
  };
});

const fleet = find("#fleet");
const motion = matchMedia("(prefers-reduced-motion: reduce)");
const stage = find(".stage");
const buttons = [...document.querySelectorAll(".controls button")];
const captions = [
  find("#caption")?.textContent,
  "Lint, types and tests run on every PR. In this example, PR 03 fails a test.",
  "PR 03 stays on hold for verification. The other four can proceed to individual merge checks.",
];
const routes = [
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
const clamp = (n) => Math.min(1, Math.max(0, n));
function smooth(n) {
  const u = clamp(n);
  return u * u * (3 - 2 * u);
}
const mix = (a, b, t) => a + (b - a) * t;
const bar = find("header");
let active = -1;
function select(step) {
  if (!fleet || step === active) return;
  active = step;
  buttons.forEach((btn, i) => btn.setAttribute("aria-pressed", i === step));
  find("#caption").textContent = captions[step];
  document.querySelectorAll(".ship").forEach((el, i) => {
    const [x, y, k] = routes[i][step];
    el.style.cssText =
      "left:" +
      x +
      "%;top:" +
      y +
      "%;--scale:" +
      k +
      ";transform:translate(-50%,-50%)";
    const held = i === 2 && step > 0;
    const text =
      "PR 0" +
      (i + 1) +
      (held ? " / HOLD" : ["", " / PASS", " / REVIEW"][step]);
    el.classList.toggle("held", held);
    el.querySelector("span").textContent = text;
    if (tags[i]) {
      tags[i].textContent = text;
      tags[i].classList.toggle("hold", held);
    }
  });
}
buttons.forEach(
  (btn, i) =>
    (btn.onclick = () => {
      if (motion.matches) select(i);
      else
        scrollTo({
          top:
            scrollY +
            fleet.getBoundingClientRect().top -
            bar.offsetHeight +
            (i * (fleet.offsetHeight - stage.offsetHeight)) / 2,
          behavior: "smooth",
        });
    }),
);

function layer(parent, name) {
  const el = document.createElement("div");
  el.className = name;
  el.setAttribute("aria-hidden", "true");
  parent.append(el);
  return el;
}
const world = layer(document.body, "horizon");
find("main").before(world);
const range = layer(world, "range"),
  distant = layer(world, "cloud"),
  sunset = layer(world, "sunset"),
  dusk = layer(world, "dusk"),
  haze = layer(world, "haze");
const sky = layer(document.body, "airspace"),
  cap = layer(sky, "window");
const flyers = routes.map(() => {
  const ship = layer(sky, "flyer");
  ship.innerHTML = '<img src="/assets/ship.webp" alt="">';
  return ship;
});
const near = layer(sky, "cloud");
const crossing = layer(sky, "cloud crossing");
const tags = routes.map(() => layer(sky, "tag"));
const move = (el, x, y, extra = "") =>
  (el.style.transform = "translate3d(" + x + "px," + y + "px,0) " + extra);
const mobile = matchMedia("(max-width:760px)");
let scene;
function measure() {
  const w = sky.clientWidth,
    h = sky.clientHeight;
  const start = fleet
    ? scrollY + fleet.getBoundingClientRect().top - bar.offsetHeight
    : Infinity;
  const duration = fleet ? fleet.offsetHeight - stage.offsetHeight : 1;
  scene = {
    w,
    h,
    start,
    duration,
    windowHeight: cap.offsetHeight,
    max: document.documentElement.scrollHeight - innerHeight,
  };
}
// All layers sample the same scroll clock. No timed animation needs to
// finish before a visitor can reverse, use a chapter link or resize.
function paint() {
  const { w, h, start, duration, windowHeight, max } = scene;
  const y = Math.max(0, scrollY),
    phone = mobile.matches;
  const approach = (y - start) / h,
    exit = (y - start - duration) / h;
  const night =
    smooth((approach + 1.02) / 0.67) * (1 - smooth((exit - 0.24) / 0.72));
  const split = smooth((approach + 0.85) / 0.85) * (1 - smooth(exit / 0.73));
  const t = clamp((y - start) / duration) * 2;
  const leg = Math.min(1, Math.floor(t)),
    u = smooth(t - leg);
  select(Math.round(t));
  const progress = y / Math.max(1, max);
  const arc = y / h;
  const wave = Math.sin(arc * 1.77);
  move(
    range,
    -w * 0.048 * Math.cos(progress * 6),
    h * 0.047 * wave,
    "scale(" + (1.04 + 0.08 * Math.sin(progress * 3)) + ")",
  );
  move(dusk, w * (0.04 - 0.04 * t), h * (0.05 - 0.05 * t));
  sunset.style.opacity = Math.sin(night * Math.PI) * 0.88;
  dusk.style.opacity = night * night;
  const crossingTime = clamp((approach + 1.1) / 1.24);
  move(
    crossing,
    w * (1.06 - crossingTime * (phone ? 1.75 : 1.28)),
    h * (0.56 - 0.35 * crossingTime),
  );
  crossing.style.opacity = 0.9 * Math.sin(crossingTime * Math.PI);
  haze.style.opacity =
    (phone ? 1 : 0.48 + 0.52 * smooth(arc * 2)) * (1 - night);
  cap.style.opacity = 1 - night;
  move(distant, w * (0.56 - 0.14 * arc), h * (0.21 + 0.06 * wave));
  distant.style.opacity = 1 - night;
  move(
    near,
    w * (0.82 - 0.29 * arc),
    phone ? windowHeight * 0.62 : h * (0.59 - 0.08 * wave),
  );
  near.style.opacity = (1 - night) * (1 - smooth(arc / 1.45));
  // The lead craft becomes PR 03. The others emerge from its silhouette.
  const leadX = w * (phone ? 0.5 + 0.077 * wave : 0.746 + 0.044 * wave);
  const leadY = phone ? windowHeight * 0.41 : h * (0.44 - 0.14 * wave);
  const size = phone
    ? Math.min(windowHeight * 1.55, w * 0.84)
    : Math.min(w * (0.46 - 0.16 * smooth(arc) + 0.052 * wave), h * 0.98);
  const box = phone ? [0.05, 0.24, 0.9, 0.44] : [0.41, 0.06, 0.56, 0.82];
  flyers.forEach((flyer, i) => {
    const tag = tags[i];
    const [px, py, k] = routes[i][leg].map((v, j) =>
      mix(v, routes[i][leg + 1][j], u),
    );
    const x = mix(leadX, w * (box[0] + (box[2] * px) / 100), split);
    const yy = mix(leadY, h * (box[1] + (box[3] * py) / 100), split);
    const width = mix(
      i === 2 ? size : size * 0.35,
      w * box[2] * k * (h < 530 ? 0.29 : 0.39),
      split,
    );
    const tilt =
      (1 - split) * (-4 + wave * 6) + Math.sin(t * Math.PI) * (i - 2) * 2;
    move(
      flyer,
      x,
      yy,
      "translate(-50%,-50%) rotate(" +
        tilt +
        "deg) scale(" +
        width / (w * 0.5) +
        ")",
    );
    flyer.style.opacity = i === 2 ? 1 : smooth((split - 0.12) / 0.24);
    move(tag, x, yy + width * 0.25, "translateX(-50%)");
    tag.style.opacity = smooth((split - 0.78) / 0.22);
  });
  if (stage)
    stage.style.opacity =
      smooth((approach + 0.68) / 0.4) * (1 - smooth(exit / 0.62));
}
let frame = 0;
function refresh() {
  if (!frame && !motion.matches)
    frame = requestAnimationFrame(() => {
      frame = 0;
      paint();
    });
}
function layout() {
  if (!motion.matches) {
    measure();
    refresh();
  }
}
function configure() {
  document.body.classList.toggle("flying", !motion.matches);
  sky.hidden = world.hidden = motion.matches;
  if (motion.matches) {
    cancelAnimationFrame(frame);
    frame = 0;
    if (stage) stage.style.opacity = "";
    select(Math.max(0, active));
  } else {
    measure();
    paint();
  }
}
configure();
new ResizeObserver(layout).observe(find("main"));
addEventListener("scroll", refresh, { passive: true });
addEventListener("resize", layout);
motion.onchange = configure;

document.querySelectorAll("#verification details").forEach((item) => {
  item.addEventListener("toggle", () => {
    if (item.open && item.querySelector("summary") === document.activeElement) {
      item.scrollIntoView({ block: "start" });
    }
  });
});
