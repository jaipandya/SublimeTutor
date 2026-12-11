/* Sublime Tutor site: platform-aware shortcuts and a tiny practice editor. */
(() => {
  "use strict";

  const SHORTCUTS = window.SHORTCUTS || {};
  const PLATFORMS = ["osx", "windows", "linux"];
  const STORAGE_KEY = "sublime-tutor-platform";

  const MAC_GLYPHS = { Cmd: "⌘", Option: "⌥", Shift: "⇧", Ctrl: "⌃", Return: "↩", Delete: "⌫" };
  const VALUES = {
    enter: { osx: "Return", windows: "Enter", linux: "Enter" },
    packages: {
      osx: "~/Library/Application Support/Sublime Text/Packages",
      windows: "%APPDATA%\\Sublime Text\\Packages",
      linux: "~/.config/sublime-text/Packages",
    },
    dir: { osx: "macos", windows: "windows", linux: "linux" },
  };

  /* ---------- Platform ---------- */

  function detectPlatform() {
    const hint = (navigator.userAgentData && navigator.userAgentData.platform) ||
      navigator.platform || navigator.userAgent || "";
    if (/mac|iphone|ipad|ipod/i.test(hint)) return "osx";
    if (/linux|x11|cros|bsd/i.test(hint) && !/android/i.test(hint)) return "linux";
    return "windows";
  }

  function savedPlatform() {
    try {
      const value = localStorage.getItem(STORAGE_KEY);
      return PLATFORMS.includes(value) ? value : null;
    } catch {
      return null;
    }
  }

  let platform = savedPlatform() || detectPlatform();

  function keycap(name) {
    const cap = document.createElement("kbd");
    const glyph = platform === "osx" && MAC_GLYPHS[name];
    if (glyph) {
      cap.className = "has-glyph";
      cap.innerHTML = `<span class="glyph" aria-hidden="true">${glyph}</span>`;
      cap.append(name);
    } else {
      cap.textContent = name;
    }
    return cap;
  }

  /* "Cmd + K, Cmd + U" becomes nested <kbd> elements, one per key. */
  function renderCombo(el, presses) {
    el.className = "combo";
    el.replaceChildren();
    el.setAttribute("aria-label", presses.join(", then "));
    presses.forEach((press, i) => {
      if (i) {
        const then = document.createElement("span");
        then.className = "then";
        then.setAttribute("aria-hidden", "true");
        then.textContent = "then";
        el.append(then);
      }
      press.split(" + ").forEach((key, j) => {
        if (j) {
          const plus = document.createElement("span");
          plus.className = "plus";
          plus.setAttribute("aria-hidden", "true");
          plus.textContent = "+";
          el.append(plus);
        }
        const cap = keycap(key);
        cap.setAttribute("aria-hidden", "true");
        el.append(cap);
      });
    });
  }

  function applyPlatform() {
    document.querySelectorAll("[data-k], [data-m]").forEach((el) => {
      const entry = SHORTCUTS[el.dataset.k || el.dataset.m];
      const presses = entry && entry[platform];
      if (!presses) return;
      if (el.hasAttribute("data-plain")) {
        el.textContent = "`" + presses.join(", ") + "`";
      } else {
        renderCombo(el, presses);
      }
    });
    document.querySelectorAll("kbd[data-v]").forEach((el) => {
      renderCombo(el, [VALUES[el.dataset.v][platform]]);
    });
    document.querySelectorAll("code[data-v]").forEach((el) => {
      el.textContent = VALUES[el.dataset.v][platform];
    });
    document.querySelectorAll("[data-dir]").forEach((el) => {
      el.textContent = VALUES.dir[platform];
    });
    const radio = document.querySelector(`.platform input[value="${platform}"]`);
    if (radio) radio.checked = true;
  }

  document.querySelectorAll(".platform input").forEach((input) => {
    input.addEventListener("change", () => {
      platform = input.value;
      try { localStorage.setItem(STORAGE_KEY, platform); } catch { /* private mode */ }
      applyPlatform();
      editor.announce(`Showing ${input.nextElementSibling.textContent} shortcuts.`);
    });
  });

  /* ---------- Practice editor ---------- */

  const START = [
    "const theme = {",
    "  color: 'orange',",
    "  background: 'night',",
    "  accentColor: 'teal',",
    "  // color: 'blue',",
    "  fontSize: 14,",
    "};",
    "",
    "setColor(theme.color);",
  ];
  const WORD = "color";

  const editor = (() => {
    const root = document.getElementById("editor");
    const list = root ? root.querySelector("ol") : null;
    const status = document.getElementById("editor-status");
    let lines = START.slice();
    let current = 1;
    let selected = []; // occurrences of WORD that are selected, as [line, column]

    function occurrences() {
      const found = [];
      const pattern = new RegExp(`\\b${WORD}\\b`, "g");
      lines.forEach((text, line) => {
        for (const match of text.matchAll(pattern)) found.push([line, match.index]);
      });
      return found;
    }

    function classify(text) {
      const classes = new Array(text.length).fill("");
      const paint = (regex, cls, group = 0) => {
        for (const m of text.matchAll(regex)) {
          const start = m.index + (group ? m[0].indexOf(m[group]) : 0);
          const length = (group ? m[group] : m[0]).length;
          for (let i = start; i < start + length; i++) if (!classes[i]) classes[i] = cls;
        }
      };
      paint(/\/\/.*$/g, "com");
      paint(/'[^']*'/g, "str");
      paint(/\b\d+\b/g, "num");
      paint(/\bconst\b/g, "kw");
      paint(/^\s*(\w+):/g, "prop", 1);
      return classes;
    }

    function renderLine(text, line) {
      const classes = classify(text);
      const marked = new Array(text.length).fill(false);
      selected.forEach(([l, c]) => {
        if (l === line) for (let i = c; i < c + WORD.length; i++) marked[i] = true;
      });
      const li = document.createElement("li");
      let i = 0;
      while (i < text.length) {
        let j = i + 1;
        while (j < text.length && classes[j] === classes[i] && marked[j] === marked[i]) j++;
        let node = document.createTextNode(text.slice(i, j));
        if (classes[i]) {
          const span = document.createElement("span");
          span.className = classes[i];
          span.append(node);
          node = span;
        }
        if (marked[i]) {
          const mark = document.createElement("mark");
          mark.append(node);
          node = mark;
        }
        li.append(node);
        i = j;
      }
      if (line === current && !selected.length) {
        const cursor = document.createElement("span");
        cursor.className = "cursor";
        li.append(cursor);
      }
      li.classList.toggle("is-current", line === current);
      li.addEventListener("pointerdown", () => {
        current = line;
        selected = [];
        render();
      });
      return li;
    }

    function render(flash) {
      if (!list) return;
      list.replaceChildren(...lines.map(renderLine));
      if (flash !== undefined && list.children[flash]) list.children[flash].classList.add("is-flash");
    }

    function announce(message) {
      if (status) status.textContent = message;
    }

    const actions = {
      next() {
        const all = occurrences();
        if (!all.length) return announce(`There is no "${WORD}" left to select.`);
        if (selected.length === all.length) {
          return announce(`All ${all.length} are selected. In Sublime Text you could now type once to change them all.`);
        }
        // Start at the cursor line, then wrap around, like Sublime Text
        const ordered = all.filter(([l]) => l >= current).concat(all.filter(([l]) => l < current));
        const next = ordered.find(([l, c]) => !selected.some(([sl, sc]) => sl === l && sc === c));
        selected.push(next);
        render();
        const skipped = selected.length === all.length ? " accentColor and setColor were skipped: whole words only." : "";
        announce(`${selected.length} of ${all.length} "${WORD}" selected.${skipped}`);
      },
      up() {
        if (current === 0) return announce("Already at the top.");
        [lines[current - 1], lines[current]] = [lines[current], lines[current - 1]];
        current -= 1;
        selected = [];
        render(current);
        announce(`Moved line ${current + 2} up.`);
      },
      down() {
        if (current === lines.length - 1) return announce("Already at the bottom.");
        [lines[current + 1], lines[current]] = [lines[current], lines[current + 1]];
        current += 1;
        selected = [];
        render(current);
        announce(`Moved line ${current} down.`);
      },
      duplicate() {
        lines.splice(current + 1, 0, lines[current]);
        current += 1;
        selected = [];
        render(current);
        announce(`Duplicated line ${current}.`);
      },
      comment() {
        const text = lines[current];
        const match = text.match(/^(\s*)\/\/ ?(.*)$/);
        lines[current] = match ? match[1] + match[2] : text.replace(/^(\s*)/, "$1// ");
        selected = [];
        render(current);
        announce(match ? `Uncommented line ${current + 1}.` : `Commented out line ${current + 1}.`);
      },
      reset() {
        lines = START.slice();
        current = 1;
        selected = [];
        render();
        announce("Back to the start. Click a line, then press a shortcut.");
      },
    };

    /* Does a keyboard event match a press such as "Cmd + Shift + Up"? */
    function matches(event, press) {
      const keys = press.split(" + ");
      const key = keys.pop();
      const want = {
        meta: keys.includes("Cmd"),
        ctrl: keys.includes("Ctrl"),
        alt: keys.includes("Option") || keys.includes("Alt"),
        shift: keys.includes("Shift"),
      };
      if (event.metaKey !== want.meta || event.ctrlKey !== want.ctrl ||
          event.altKey !== want.alt || event.shiftKey !== want.shift) return false;
      const code = event.code || "";
      const pressed = code.startsWith("Key") ? code.slice(3)
        : code.startsWith("Arrow") ? code.slice(5)
        : code === "Slash" ? "/" : event.key;
      return pressed.toUpperCase() === key.toUpperCase();
    }

    const KEYED = { next: "find_under_expand", up: "swap_line_up", down: "swap_line_down",
                    duplicate: "duplicate_line", comment: "toggle_comment" };

    function press(action) {
      document.querySelectorAll(`[data-action="${action}"] kbd kbd`).forEach((cap) => {
        cap.classList.add("is-down");
        setTimeout(() => cap.classList.remove("is-down"), 180);
      });
      actions[action]();
    }

    if (root) {
      root.addEventListener("keydown", (event) => {
        for (const [action, name] of Object.entries(KEYED)) {
          const presses = (SHORTCUTS[name] || {})[platform] || [];
          if (presses.length === 1 && matches(event, presses[0])) {
            event.preventDefault();
            press(action);
            return;
          }
        }
        const plain = !event.metaKey && !event.ctrlKey && !event.altKey && !event.shiftKey;
        if (plain && (event.key === "ArrowUp" || event.key === "ArrowDown")) {
          event.preventDefault();
          current = Math.max(0, Math.min(lines.length - 1, current + (event.key === "ArrowUp" ? -1 : 1)));
          selected = [];
          render();
        } else if (plain && event.key === "Escape") {
          selected = [];
          render();
          announce("Back to a single cursor.");
        }
      });
      root.addEventListener("pointerdown", () => root.focus());
      document.querySelectorAll("[data-action]").forEach((button) => {
        button.addEventListener("click", () => press(button.dataset.action));
      });
      render();
    }

    return { announce };
  })();

  applyPlatform();

  /* The copyright year follows the calendar; the "Updated" date does not. */
  document.querySelectorAll("[data-year]").forEach((el) => {
    el.textContent = String(Math.max(2026, new Date().getFullYear()));
  });

  /* ---------- Social proof ---------- */

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const format = (n) => Math.round(n).toLocaleString("en-US");

  function countUp(el, target) {
    if (reduceMotion) { el.textContent = format(target); return; }
    const start = performance.now();
    const duration = 1600;
    const step = (now) => {
      const t = Math.min(1, (now - start) / duration);
      el.textContent = format(target * (1 - Math.pow(1 - t, 3)));
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /* The last Package Control total, plus its measured daily install rate */
  const installs = document.querySelector("[data-installs]");
  if (installs) {
    const { base, since, rate } = installs.dataset;
    const days = Math.max(0, (Date.now() - Date.parse(since)) / 86400000);
    const total = Number(base) + Math.floor(Number(rate) * days);
    installs.textContent = format(total);
    if ("IntersectionObserver" in window && !reduceMotion) {
      new IntersectionObserver((entries, observer) => {
        if (entries[0].isIntersecting) {
          countUp(installs, total);
          observer.disconnect();
        }
      }, { threshold: .6 }).observe(installs);
    }
  }

  /* Live GitHub numbers; the numbers in the page stay if this fails */
  fetch("https://api.github.com/repos/jaipandya/SublimeTutor", { headers: { Accept: "application/vnd.github+json" } })
    .then((response) => (response.ok ? response.json() : null))
    .then((repo) => {
      if (!repo) return;
      document.querySelectorAll("[data-stars]").forEach((el) => { el.textContent = format(repo.stargazers_count); });
      document.querySelectorAll("[data-forks]").forEach((el) => { el.textContent = format(repo.forks_count); });
    })
    .catch(() => {});

  /* ---------- Reveal on scroll ---------- */

  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach((el) => observer.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }
})();
