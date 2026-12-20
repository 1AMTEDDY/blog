const root = document.documentElement;
const theme = document.querySelector("#theme");
theme.hidden = false;
function labelTheme() {
  theme.setAttribute("aria-pressed", root.dataset.theme !== "light");
  theme.title =
    root.dataset.theme === "light"
      ? "Switch to dark mode"
      : "Switch to light mode";
}
labelTheme();
theme.addEventListener("click", () => {
  root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
  try {
    localStorage.setItem("reading-theme", root.dataset.theme);
  } catch {}
  labelTheme();
});

function initArchive() {
  const query = document.querySelector("#query");
  const topic = document.querySelector("#topic");
  const params = new URLSearchParams(location.search);
  const items = [...document.querySelectorAll(".posts li")].map((el) => ({
    el,
    text: el.textContent.toLowerCase() + " " + el.dataset.search,
  }));
  query.value = params.get("q") || "";
  if ([...topic.options].some((o) => o.value === params.get("topic")))
    topic.value = params.get("topic");
  document.querySelector("#filters").hidden = false;

  function filter(updateURL = true) {
    const terms = query.value.trim().toLowerCase().split(/\s+/);
    let count = 0;
    for (const { el, text } of items) {
      el.hidden =
        (topic.value !== "" && topic.value !== el.dataset.topic) ||
        !terms.every((term) => text.includes(term));
      if (!el.hidden) count++;
    }
    document.querySelector("#count").textContent = count;
    document.querySelector("#result").textContent =
      count + (count === 1 ? " article" : " articles");
    document.querySelector("#empty").hidden = count !== 0;
    if (updateURL) {
      const url = new URL(location.href);
      for (const [key, val] of [
        ["topic", topic.value],
        ["q", query.value.trim()],
      ]) {
        if (val) url.searchParams.set(key, val);
        else url.searchParams.delete(key);
      }
      try {
        history.replaceState(null, "", url);
      } catch {}
    }
  }
  filter(false);
  query.addEventListener("input", () => filter());
  topic.addEventListener("change", () => filter());
  document.querySelector("#clear").addEventListener("click", () => {
    query.value = topic.value = "";
    filter();
    query.focus();
  });

  const feature = document.querySelector(".feature");
  const scene = feature.querySelector(".scene");
  feature.addEventListener("pointermove", (e) => {
    if (
      e.pointerType !== "mouse" ||
      matchMedia("(prefers-reduced-motion:reduce)").matches
    )
      return;
    const box = feature.getBoundingClientRect();
    scene.style.setProperty(
      "--x",
      (0.5 - (e.clientX - box.left) / box.width) * 3 + "%",
    );
    scene.style.setProperty(
      "--y",
      (0.5 - (e.clientY - box.top) / box.height) * 3 + "%",
    );
  });
}

function initPost() {
  const progress = document.createElement("div");
  progress.id = "progress";
  document.querySelector("header").append(progress);
  const prose = document.querySelector(".prose");
  function updateProgress() {
    const end = prose.getBoundingClientRect().bottom + scrollY - innerHeight;
    progress.style.transform =
      "scaleX(" + Math.min(1, scrollY / Math.max(1, end)) + ")";
  }
  window.addEventListener("scroll", updateProgress, { passive: true });
  window.addEventListener("resize", updateProgress);
  if ("ResizeObserver" in window)
    new ResizeObserver(updateProgress).observe(prose);
  updateProgress();
  for (const pre of prose.querySelectorAll("pre")) {
    pre.tabIndex = 0;
    const wrap = document.createElement("div");
    wrap.className = "code";
    const copy = document.createElement("button");
    copy.textContent = "Copy code";
    copy.setAttribute("aria-live", "polite");
    pre.replaceWith(wrap);
    wrap.append(copy, pre);
    let timer;
    copy.addEventListener("click", async () => {
      clearTimeout(timer);
      try {
        await navigator.clipboard.writeText(pre.innerText);
        copy.textContent = "Copied";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(pre);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        copy.textContent = "Code selected — copy manually";
      }
      timer = setTimeout(() => (copy.textContent = "Copy code"), 2500);
    });
  }
}

if (document.querySelector("#articles")) initArchive();
if (document.querySelector("article")) initPost();
