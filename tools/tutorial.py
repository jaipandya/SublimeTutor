"""Render the Sublime Tutor lessons for macOS, Windows and Linux.

The lessons live once, as templates, in source/tutorial. Shortcuts are never
typed into a template. Templates name them instead, and the platform's keys
come from source/shortcuts.json:

    {{key:find}}         a key binding, e.g. `Cmd + F` or `Ctrl + F`
    {{mouse:add_cursor}} a mouse action, e.g. `Cmd + Click`
    {{menu:settings}}    a menu path, e.g. `Preferences > Settings`
    {{palette:settings}} a command palette entry, e.g. `Preferences: Settings`
    {{var:primary}}      a plain word from "vars", e.g. Cmd or Ctrl

Lines can be limited to some platforms:

    {% if osx %}
    Only on macOS.
    {% elif windows linux %}
    Only on Windows and Linux.
    {% else %}
    Everywhere else.
    {% endif %}

Run `python3 tools/build.py` after editing a template, and commit both the
template and the generated files under tutorial/.
"""
import io
import json
import os
import re
import textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_DIR = os.path.join(ROOT, "source", "tutorial")
SHORTCUTS_PATH = os.path.join(ROOT, "source", "shortcuts.json")
OUTPUT_DIR = os.path.join(ROOT, "tutorial")

# Platform names as returned by sublime.platform()
PLATFORMS = ("osx", "windows", "linux")

TOKEN = re.compile(r"\{\{\s*(key|mouse|menu|palette|var):([a-z0-9_]+)\s*\}\}")
DIRECTIVE = re.compile(r"^\s*\{%\s*(if|elif|else|endif)\b([^%]*)%\}\s*$")
ANY_TEMPLATE_SYNTAX = re.compile(r"\{\{|\}\}|\{%|%\}")

MODIFIER_ORDER = {
    "osx": ["ctrl", "super", "alt", "shift"],
    "windows": ["ctrl", "alt", "shift", "super"],
    "linux": ["ctrl", "alt", "shift", "super"],
}
MODIFIER_NAMES = {
    "osx": {"ctrl": "Ctrl", "super": "Cmd", "alt": "Option", "shift": "Shift"},
    "windows": {"ctrl": "Ctrl", "super": "Win", "alt": "Alt", "shift": "Shift"},
    "linux": {"ctrl": "Ctrl", "super": "Super", "alt": "Alt", "shift": "Shift"},
}
KEY_NAMES = {
    "enter": {"osx": "Return", "windows": "Enter", "linux": "Enter"},
    "backspace": {"osx": "Delete", "windows": "Backspace", "linux": "Backspace"},
    # A Mac's forward delete is Fn + Delete on keyboards without that key
    "delete": {"osx": "Delete", "windows": "Delete", "linux": "Delete"},
    "escape": "Esc",
    "space": "Space",
    "tab": "Tab",
    "up": "Up",
    "down": "Down",
    "left": "Left",
    "right": "Right",
    "home": "Home",
    "end": "End",
    "pageup": "Page Up",
    "pagedown": "Page Down",
    "forward_slash": "/",
    "minus": "-",
    "backquote": "`",
}
# Different spellings Sublime Text accepts for the same key
KEY_ALIASES = {
    "/": "forward_slash",
    "-": "minus",
    "`": "backquote",
    "=": "equals",
    "+": "plus",
    "option": "alt",
    "command": "super",
    "cmd": "super",
    "control": "ctrl",
}
MOUSE_BUTTONS = {
    ("button1", "click"): "Click",
    ("button1", "drag"): "Drag",
    ("button2", "click"): "Right-Click",
    ("button2", "drag"): "Right-Button Drag",
    ("button3", "click"): "Middle-Click",
    ("button3", "drag"): "Middle-Button Drag",
}


class TemplateError(Exception):
    pass


def load_shortcuts(path=SHORTCUTS_PATH):
    with io.open(path, encoding="utf-8") as handle:
        return json.load(handle)


def resolve(entry, platform):
    """Return the entry's spec for a platform, or None if not available."""
    spec = {k: v for k, v in entry.items() if k not in PLATFORMS and k != "all"}
    spec.update(entry.get("all", {}))
    spec.update(entry.get(platform, {}))
    if not any(field in spec for field in ("keys", "button", "path", "caption")):
        return None
    return spec


def normalize_key(key):
    """Canonical form of one key press, e.g. 'alt+super+g' -> 'alt+super+g'.

    Modifiers are sorted, and aliases like '/' and 'forward_slash' agree, so
    two spellings of the same key compare equal.
    """
    parts = key.lower().split("+")
    # A key that is itself "+" shows up as an empty last part
    if parts[-1] == "" and len(parts) > 1:
        parts = parts[:-2] + ["+"]
    *modifiers, main = parts
    modifiers = sorted(KEY_ALIASES.get(m, m) for m in modifiers)
    main = KEY_ALIASES.get(main, main)
    return "+".join(modifiers + [main])


def normalize_keys(keys):
    return tuple(normalize_key(k) for k in keys)


def format_key(key, platform):
    parts = key.split("+")
    *modifiers, main = parts
    modifiers = [KEY_ALIASES.get(m, m) for m in modifiers]
    unknown = set(modifiers) - set(MODIFIER_ORDER[platform])
    if unknown:
        raise TemplateError("unknown modifier %s in %r" % (sorted(unknown), key))
    names = [MODIFIER_NAMES[platform][m] for m in MODIFIER_ORDER[platform] if m in modifiers]
    main = KEY_ALIASES.get(main, main)
    name = KEY_NAMES.get(main)
    if isinstance(name, dict):
        name = name[platform]
    if name is None:
        if re.match(r"^f\d{1,2}$", main):
            name = main.upper()
        elif len(main) == 1:
            name = main.upper()
        else:
            raise TemplateError("no display name for key %r" % main)
    if platform == "osx" and main == "delete":
        names.insert(0, "Fn")
    return " + ".join(names + [name])


def format_keys(keys, platform):
    return ", ".join(format_key(k, platform) for k in keys)


def format_mouse(spec, platform):
    modifiers = [KEY_ALIASES.get(m, m) for m in spec.get("modifiers", [])]
    names = [MODIFIER_NAMES[platform][m] for m in MODIFIER_ORDER[platform] if m in modifiers]
    action = MOUSE_BUTTONS[(spec["button"], spec["action"])]
    return " + ".join(names + [action])


def code_span(text):
    """Wrap text in a Markdown code span, coping with backticks inside."""
    if "`" in text:
        return "`` %s ``" % text
    return "`%s`" % text


def render_token(kind, name, platform, table):
    if kind == "var":
        try:
            return table["vars"][platform][name]
        except KeyError:
            raise TemplateError("unknown variable %r" % name)
    section = {"key": "keys", "mouse": "mouse", "menu": "menus", "palette": "palette"}[kind]
    entry = table[section].get(name)
    if entry is None:
        raise TemplateError("unknown %s %r" % (kind, name))
    spec = resolve(entry, platform)
    if spec is None:
        raise TemplateError("%s %r is not available on %s" % (kind, name, platform))
    if kind == "key":
        return code_span(format_keys(spec["keys"], platform))
    if kind == "mouse":
        return code_span(format_mouse(spec, platform))
    if kind == "menu":
        return code_span(" > ".join(spec["path"]))
    return code_span(spec["caption"])


def known_spans(platform, table):
    """Every code span the tokens can produce for a platform."""
    spans = set()
    for kind, section in (("key", "keys"), ("mouse", "mouse"), ("menu", "menus"), ("palette", "palette")):
        for name, entry in table[section].items():
            if name.startswith("_") or resolve(entry, platform) is None:
                continue
            spans.add(render_token(kind, name, platform, table))
    return spans


def select_lines(lines, platform, filename):
    """Apply {% if %} blocks, keeping the lines meant for the platform."""
    out = []
    stack = []  # one [active, already_matched] pair per open if
    for number, line in enumerate(lines, 1):
        match = DIRECTIVE.match(line)
        where = "%s:%d" % (filename, number)
        if not match:
            if all(active for active, _ in stack):
                out.append(line)
            continue
        keyword, args = match.group(1), match.group(2).split()
        if keyword in ("if", "elif"):
            bad = [a for a in args if a not in PLATFORMS]
            if bad or not args:
                raise TemplateError("%s: bad platform list %r" % (where, args))
        if keyword == "if":
            if stack:
                raise TemplateError("%s: nested {%% if %%} is not supported" % where)
            hit = platform in args
            stack.append([hit, hit])
        elif not stack:
            raise TemplateError("%s: {%% %s %%} without {%% if %%}" % (where, keyword))
        elif keyword == "elif":
            hit = not stack[-1][1] and platform in args
            stack[-1] = [hit, stack[-1][1] or hit]
        elif keyword == "else":
            stack[-1] = [not stack[-1][1], True]
        else:
            stack.pop()
    if stack:
        raise TemplateError("%s: missing {%% endif %%}" % filename)
    return out


SETEXT = re.compile(r"^(=+|-+)\s*$")
FENCE = re.compile(r"^\s*```")


def fix_setext_underlines(lines):
    """Make every Setext heading underline exactly as long as its title.

    Keys differ in length between platforms, so a title like
    "Goto Anything (`Cmd + P`)" needs a different underline on each.
    """
    out = []
    in_fence = False
    for line in lines:
        if FENCE.match(line):
            in_fence = not in_fence
        elif (not in_fence and SETEXT.match(line) and out and out[-1].strip()
              and not SETEXT.match(out[-1])):
            line = line.strip()[0] * len(out[-1].rstrip())
        out.append(line)
    return out


WIDTH = 79  # the tutorial's ruler is at column 80
LIST_ITEM = re.compile(r"^(\s*)([*-]|\d+\.)(\s+)")
CODE_SPAN = re.compile(r"(`+)(.+?)\1")
NBSP = "\u00a0"


def _wrap(text, first_indent, rest_indent):
    # Keep code spans such as `Cmd + Shift + P` on one line
    protected = CODE_SPAN.sub(lambda m: m.group(0).replace(" ", NBSP), text)
    lines = textwrap.wrap(protected, width=WIDTH, initial_indent=first_indent,
                          subsequent_indent=rest_indent, break_long_words=False,
                          break_on_hyphens=False)
    return [line.replace(NBSP, " ") for line in lines]


def _reflow_block(block):
    """Re-wrap one block of consecutive non-blank lines."""
    if any(SETEXT.match(line) for line in block):
        return block
    first = block[0]
    if not LIST_ITEM.match(first) and len(first) - len(first.lstrip()) >= 4:
        return block  # indented code
    if not LIST_ITEM.match(first):
        indent = first[:len(first) - len(first.lstrip())]
        return _wrap(" ".join(l.strip() for l in block), indent, indent)
    out = []
    items = []
    for line in block:
        if LIST_ITEM.match(line) or not items:
            items.append([line])
        else:
            items[-1].append(line)
    for item in items:
        match = LIST_ITEM.match(item[0])
        prefix = match.group(0)
        hanging = " " * len(prefix)
        body = " ".join([item[0][len(prefix):].strip()] + [l.strip() for l in item[1:]])
        out.extend(_wrap(body, prefix, hanging))
    return out


def reflow_markdown(lines):
    """Wrap Markdown paragraphs and list items at the ruler.

    Fenced code blocks, indented code blocks and headings are left alone.
    """
    out = []
    block = []
    in_fence = False

    def flush():
        if block:
            out.extend(_reflow_block(block))
            del block[:]

    for line in lines:
        if FENCE.match(line):
            flush()
            in_fence = not in_fence
            out.append(line)
        elif in_fence:
            out.append(line)
        elif not line.strip():
            flush()
            out.append(line)
        else:
            block.append(line)
    flush()
    return out


def render_text(text, platform, table, filename="<template>"):
    lines = select_lines(text.split("\n"), platform, filename)

    def substitute(match):
        return render_token(match.group(1), match.group(2), platform, table)

    rendered = []
    for number, line in enumerate(lines, 1):
        try:
            line = TOKEN.sub(substitute, line)
        except TemplateError as error:
            raise TemplateError("%s: %s" % (filename, error))
        if ANY_TEMPLATE_SYNTAX.search(line):
            raise TemplateError("%s: unrecognised template syntax in %r" % (filename, line))
        rendered.append(line)
    if filename.endswith(".md"):
        rendered = fix_setext_underlines(reflow_markdown(rendered))
    return "\n".join(rendered)


def template_files():
    """Relative paths of every template, sorted."""
    paths = []
    for folder, _, files in os.walk(SOURCE_DIR):
        for name in files:
            if name.startswith("."):
                continue
            full = os.path.join(folder, name)
            paths.append(os.path.relpath(full, SOURCE_DIR).replace(os.sep, "/"))
    return sorted(paths)


def output_dir(platform, table=None):
    table = table or load_shortcuts()
    return os.path.join(OUTPUT_DIR, table["vars"][platform]["tutor_dir"])


def render_all(table=None):
    """Return {absolute output path: rendered text} for every platform."""
    table = table or load_shortcuts()
    result = {}
    for platform in PLATFORMS:
        for relative in template_files():
            with io.open(os.path.join(SOURCE_DIR, relative), encoding="utf-8") as handle:
                text = handle.read()
            out_path = os.path.join(output_dir(platform, table), *relative.split("/"))
            result[out_path] = render_text(text, platform, table, relative)
    return result
