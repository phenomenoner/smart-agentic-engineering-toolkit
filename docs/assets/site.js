"use strict";

// The page remains a linked document with all examples visible without JavaScript.
const zh = document.documentElement.lang.startsWith("zh");
const text = (chinese, english) => zh ? chinese : english;
const select = (query, root = document) => root.querySelector(query);
const all = (query, root = document) => Array.from(root.querySelectorAll(query));

function enableNavigation() {
  const button = select("[data-menu]");
  const nav = select("#nav");
  const expand = open => {
    button.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("expanded", open);
  };
  button.hidden = false;
  button.onclick = () => expand(!nav.classList.contains("expanded"));
  nav.addEventListener("click", () => expand(false));
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && nav.classList.contains("expanded")) {
      expand(false);
      button.focus();
    }
  });
  document.documentElement.classList.add("js");
}

function enhanceChoices(group) {
  const list = select(".choices", group);
  const links = all("a", list);
  const panels = links.map(link => document.getElementById(link.hash.slice(1)));
  const vertical = group.classList.contains("casebook");
  list.setAttribute("role", "tablist");
  list.setAttribute("aria-orientation", vertical ? "vertical" : "horizontal");

  function activate(index, updateURL) {
    links.forEach((link, i) => {
      link.setAttribute("aria-selected", String(index === i));
      link.tabIndex = index === i ? 0 : -1;
      panels[i].hidden = i !== index;
    });
    if (updateURL) {
      history.replaceState(null, "", links[index].hash);
      languageLink();
    }
  }

  links.forEach((link, i) => {
    link.id = "tab-" + panels[i].id;
    link.setAttribute("role", "tab");
    link.setAttribute("aria-controls", panels[i].id);
    panels[i].setAttribute("role", "tabpanel");
    panels[i].setAttribute("aria-labelledby", link.id);
    panels[i].tabIndex = 0;
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      activate(i, true);
    });
    link.addEventListener("keydown", event => {
      const prev = vertical ? "ArrowUp" : "ArrowLeft";
      const next = vertical ? "ArrowDown" : "ArrowRight";
      const keys = {Home: 0, End: links.length - 1, [prev]: i - 1, [next]: i + 1};
      if (!Object.hasOwn(keys, event.key)) return;
      event.preventDefault();
      const index = (keys[event.key] + links.length) % links.length;
      links[index].focus();
      activate(index, true);
    });
  });
  const fromURL = () => links.findIndex(link => link.hash === location.hash);
  activate(Math.max(fromURL(), 0), false);
  window.addEventListener("hashchange", () => {
    const index = fromURL();
    if (index !== -1) {
      activate(index, false);
      group.scrollIntoView({block: "start"});
    }
  });
  if (fromURL() !== -1) {
    window.addEventListener("load", () => group.scrollIntoView({block: "start", behavior: "instant"}), {once: true});
  }
}

function languageLink() {
  const link = select("[data-language]");
  const url = new URL(link.href);
  url.hash = document.getElementById(location.hash.slice(1)) ? location.hash : "";
  link.href = url;
}

function enableCopy() {
  let timer;
  const notice = select(".notice");
  for (const button of all("[data-copy]")) {
    button.hidden = false;
    button.addEventListener("click", async () => {
      const source = select("blockquote, code", button.closest(".prompt, .cmd"));
      clearTimeout(timer);
      try {
        await navigator.clipboard.writeText(source.textContent);
        notice.textContent = text("已複製到剪貼簿", "Copied to clipboard");
      } catch {
        const range = document.createRange();
        range.selectNodeContents(source);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        notice.textContent = text("已選取文字，請使用裝置的複製功能。", "Text selected. Use your device’s Copy command.");
      }
      timer = setTimeout(() => { notice.textContent = ""; }, 3500);
    });
  }
}

// The user opens A, then B. Only the response order changes.
function replay(first) {
  const a = { id: 1, value: "A" };
  const b = { id: 2, value: "B" };
  const latestRequestId = b.id;
  const responses = first === "A" ? [a, b] : [b, a];
  let unguarded;
  let guarded;
  for (const response of responses) {
    unguarded = response.value;
    if (response.id === latestRequestId) guarded = response.value;
  }
  select("[data-early]").textContent = responses[0].value;
  select("[data-late]").textContent = responses[1].value;
  select("[data-actual]").textContent = unguarded;
  select("[data-safe]").textContent = guarded;
  select(".actual").dataset.match = String(unguarded === guarded);
  select("[data-conclusion]").textContent = unguarded === guarded
    ? text("兩種做法都顯示 B。只測這個順序會漏掉錯誤。", "Both show B. Testing only this order misses the bug.")
    : text("畫面應停在 B。這個順序能讓舊程式的錯誤現形。", "The screen should show B. This order exposes the bug.");
}

enableNavigation();
enableCopy();
all(".switcher").forEach(enhanceChoices);
select(".control").hidden = false;
for (const button of all("[data-first]")) {
  button.addEventListener("click", () => {
    for (const node of all("[data-first]")) node.setAttribute("aria-pressed", String(button === node));
    replay(button.dataset.first);
  });
}
languageLink();
window.addEventListener("hashchange", languageLink);
