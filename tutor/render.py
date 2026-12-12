"""The coach panel's HTML, built from a small set of components. Pure Python.

Sublime Text draws it with minihtml, a subset of HTML and CSS. Colours come
from the user's colour scheme (var(--foreground), var(--greenish) and so on),
so the coach fits light and dark schemes alike.

Everything follows one design system:

- Tokens: a spacing scale, a type scale, two radii and a handful of colours.
  The stylesheet is generated from them; no screen sets its own sizes.
- Components: header, title, lead, section, text, keys, callout, card, row,
  choices, code, columns, actions and footer. Every component is a block
  whose spacing comes from the scale: a gap below it, padding inside it.
- One bold element per screen: the keycaps. One accent: the scheme's orange.
"""
import html
import json
import re

from . import course, drills, edits, leitner, questions

# ----- tokens -------------------------------------------------------------------

SPACE = {1: "0.25rem", 2: "0.5rem", 3: "0.75rem", 4: "1rem", 5: "1.25rem", 6: "1.5rem",
         7: "1.75rem", 8: "2rem"}
TYPE = {"xs": "0.8rem", "sm": "0.875rem", "md": "1rem", "lg": "1.125rem", "xl": "1.375rem",
        "xxl": "1.75rem", "display": "2.5rem"}
RADIUS = {"r_sm": "0.3rem", "r_md": "0.55rem"}
COLOR = {
    "text": "var(--foreground)",
    "muted": "color(var(--foreground) alpha(0.62))",
    "faint": "color(var(--foreground) alpha(0.12))",
    "line": "color(var(--foreground) alpha(0.09))",
    "surface": "color(var(--background) blend(var(--foreground) 94%))",
    "raised": "color(var(--background) blend(var(--foreground) 86%))",
    "edge": "color(var(--background) blend(var(--foreground) 66%))",
    "accent": "var(--orangish)",
    "success": "var(--greenish)",
    "danger": "var(--redish)",
    "warning": "var(--yellowish)",
}
GAP = SPACE[5]          # the space below every block component


def _tint(color, alpha):
    return "color(%s alpha(%s))" % (color, alpha)


TINTS = {
    "success_bg": _tint(COLOR["success"], 0.15), "danger_bg": _tint(COLOR["danger"], 0.15),
    "warning_bg": _tint(COLOR["warning"], 0.15), "accent_bg": _tint(COLOR["accent"], 0.13),
    "accent_cell": _tint(COLOR["accent"], 0.26), "success_cell": _tint(COLOR["success"], 0.3),
    "danger_cell": _tint(COLOR["danger"], 0.22),
}

CSS = """
html { background-color: var(--background); }
body { margin: 0; padding: {s6} {s7} {s8} {s7}; color: {text}; font-family: system;
       font-size: {md}; line-height: 1.5; }
a { color: {accent}; text-decoration: none; }

.header { margin: 0 0 {s6} 0; }
.crumb { font-size: {sm}; color: {muted}; margin: 0 0 {s2} 0; }
.pill { display: inline-block; width: 1.9rem; height: 0.4rem; margin: 0 0.3rem 0 0;
        border-radius: 0.2rem; background-color: {faint}; }
.dense .pill { width: 0.95rem; margin: 0 0.2rem 0 0; }
.pill.done, .pill.right { background-color: {success}; }
.pill.now { background-color: {accent}; }
.pill.wrong { background-color: {danger}; }
.small-pills .pill { width: 1.3rem; height: 0.35rem; }

.title { font-size: {xxl}; font-weight: bold; line-height: 1.2; margin: 0 0 {s2} 0; }
.title.display { font-size: {display}; line-height: 1.1; }
.title.question { font-size: {xl}; line-height: 1.3; margin: 0 0 {gap} 0; }
.lead { font-size: {lg}; color: {muted}; margin: 0 0 {gap} 0; }
.section { font-size: {md}; font-weight: bold; margin: {s6} 0 {s3} 0; }
.text { margin: 0 0 {s3} 0; }
.task { font-size: {lg}; }
.label { font-size: {sm}; color: {muted}; margin: 0 0 {s2} 0; }
.muted { color: {muted}; }
.small { font-size: {sm}; }
.strong { font-weight: bold; }

.code-inline { font-family: monospace; font-size: 0.92em; padding: 0 0.3rem;
               border-radius: {r_sm}; background-color: {raised}; }
.code-line { font-family: monospace; font-size: {sm}; margin: {s2} 0 0 0;
             padding: {s1} {s3}; border-radius: {r_sm}; background-color: {surface}; }

.keys { margin: {s3} 0 {gap} 0; padding: {s5} {s4}; border-radius: {r_md};
        background-color: {surface}; line-height: 1; }
.cap { display: inline; font-family: system; font-weight: bold; color: {text};
       background-color: {raised}; border-bottom: 0.16em solid {edge};
       border-radius: 0.3em; padding: 0.22em 0.55em; }
.lg { font-size: 1.35rem; }
.lg .cap { border-radius: 0.32em; padding: 0.32em 0.65em; }
.md { font-size: 1.1rem; }
.sm { font-size: 0.92rem; }
.sm .cap { padding: 0.18em 0.45em; }
.then { color: {muted}; font-size: {sm}; }

.callout { padding: {s3} {s4}; border-radius: {r_md}; margin: 0 0 {gap} 0;
           background-color: {surface}; line-height: 1.7; }
.callout.success { background-color: {success_bg}; }
.callout.danger { background-color: {danger_bg}; }
.callout.warning { background-color: {warning_bg}; }
.callout .head { font-weight: bold; }
.success .head { color: {success}; }
.danger .head { color: {danger}; }
.warning .head { color: {warning}; }
.accent { font-weight: bold; color: {accent}; }

.card { padding: {s3} {s4}; border-radius: {r_md}; margin: 0 0 {s3} 0;
        background-color: {surface}; line-height: 1.8; }
.card.primary { background-color: {accent_bg}; }
.card-title { font-weight: bold; font-size: {lg}; }
.card-title a { color: {text}; }
a.whole { color: {text}; }
.row-body a.whole, .card-body a.whole { color: {muted}; }
.card-body { font-size: {sm}; color: {muted}; line-height: 1.6; }

.row { padding: {s3} 0; border-bottom: 1px solid {line}; line-height: 1.8; }
.row.last { border-bottom: 0; }
.tag { font-size: {xs}; font-weight: bold; color: {accent}; background-color: {accent_bg};
       border-radius: {r_sm}; padding: 0 0.45rem; }
.row-title { font-weight: bold; margin: 0 0 {s1} 0; }
.row-title a { color: {text}; }
.row-body { font-size: {sm}; color: {muted}; line-height: 1.6; }
.list { margin: 0 0 {gap} 0; }
.item { padding: {s2} 0; line-height: 2; }
.item-name { display: inline-block; width: 13.5rem; }
.num { font-weight: bold; color: {accent}; }
.chapter-num { display: inline-block; width: 1.15rem; }
.hint { font-size: {sm}; color: {muted}; font-weight: normal; }

.choices { margin: 0 0 {s3} 0; }
.choice { padding: {s2} {s4}; margin: 0 0 {s2} 0; border-radius: {r_md};
          background-color: {surface}; line-height: 2; }
.choice a { color: {text}; }
.choice.caps { padding: {s3} {s4}; line-height: 2.3; }
.choice.right { background-color: {success_cell}; }
.choice.wrong { background-color: {danger_cell}; }
.num.right { color: {success}; }
.num.wrong { color: {danger}; }
.num.dim { color: {muted}; }
.faded .cap { color: {muted}; }
.mark { font-size: {sm}; }
.mark.right { color: {success}; font-weight: bold; }
.mark.wrong { color: {danger}; font-weight: bold; }
.choice.dim { color: {muted}; }

.code { font-family: monospace; font-size: {sm}; line-height: 1.6; padding: {s3} {s4};
        border-radius: {r_md}; margin: 0 0 {gap} 0; background-color: {surface}; }
.cell { border-radius: 0.2rem; }
.cell.label { color: {muted}; }
.cell.cur { background-color: {accent_cell}; }
.cell.new { background-color: {success_cell}; }
.cell.gone { background-color: {danger_cell}; color: {muted}; }
.cell.right { background-color: {success_bg}; }
.cell.wrong { background-color: {danger_bg}; }
.cell.dim { color: {muted}; }
.caret { color: {accent}; font-weight: bold; }

.meter { display: inline-block; width: 0.9rem; height: 0.32rem; margin: 0 0.18rem 0 0;
         border-radius: 0.16rem; background-color: {faint}; }
.meter.on { background-color: {success}; }

.actions { margin: {s6} 0 0 0; line-height: 2; }
.actions a { font-weight: bold; font-size: {lg}; }
.footer { margin: {s8} 0 0 0; padding: {s3} 0 0 0; border-top: 1px solid {line};
          font-size: {sm}; color: {muted}; }
.footer a { color: {muted}; }
.footer a.go { color: {accent}; }
"""
# minihtml supports ".a .b" and ".a.b", but not ".a.b .c": keep selectors to those


def stylesheet():
    values = dict(COLOR)
    values.update({"s%d" % k: v for k, v in SPACE.items()})
    values.update(TYPE)
    values.update(RADIUS)
    values.update(TINTS)
    values["gap"] = GAP
    return re.sub(r"\{(\w+)\}", lambda m: values[m.group(1)], CSS)


STYLESHEET = stylesheet()
ENTER = {"osx": "Return", "windows": "Enter", "linux": "Enter"}
UNDO = "undo"
NBSP = "&nbsp;"
# Keycaps are inline: minihtml draws no gap between inline blocks, whatever
# sits between them, but keeps the spaces between inline elements
SPACER = NBSP * 2


# ----- text helpers ------------------------------------------------------------------

def esc(text):
    """Text for minihtml: <, > and & escaped. Quotes stay as they are."""
    return html.escape(text, quote=False)


def attr(text):
    """A value for a single-quoted attribute."""
    return html.escape(text, quote=False).replace("'", "&apos;").replace('"', "&quot;")


def _code_text(line):
    """A code line: leading spaces kept, the rest free to wrap."""
    stripped = line.lstrip(" ")
    return NBSP * (len(line) - len(stripped)) + esc(stripped) if line else NBSP


def rich(text):
    """Escaped text, with `code` shown as inline code.

    Code at the end of a sentence goes on its own line when it follows a
    colon (a quoted line, whatever its length, so every exercise of a step
    looks the same), or when it is long, so the sentence doesn't break in
    the middle of it.
    """
    end = re.search(r"(:\s*)?`([^`]+)`\.?$", text)
    if end and (end.group(1) or len(end.group(2)) >= 25):
        return '%s<div class="code-line">%s</div>' % (
            rich(text[:end.start()].rstrip() + ":"), _code_text(end.group(2)))
    parts = re.split(r"`([^`]*)`", text)
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            out.append('<span class="code-inline">%s</span>' % esc(part).replace(" ", NBSP))
        else:
            out.append(esc(part))
    return "".join(out)


def link(text, name, arg=None, cls=None):
    return "<a%s href='%s'>%s</a>" % (" class='%s'" % cls if cls else "",
                                     attr(href(name, arg)), text)


# ----- components ------------------------------------------------------------------

def pills(states):
    """'done', 'now', 'right', 'wrong' or '' for each item."""
    return "".join('<span class="pill %s"></span>' % s for s in states)


def header(crumb, states=None):
    """Where you are, and a progress bar of pills."""
    bar = ""
    if states is not None:
        # The &nbsp; gives the row a line to sit on: empty blocks alone have no height
        bar = '<div class="%s">%s%s</div>' % ("dense" if len(states) > 10 else "",
                                             pills(states), NBSP)
    return '<div class="header"><div class="crumb">%s</div>%s</div>' % (esc(crumb), bar)


def title(text, kind=""):
    return '<div class="title %s">%s</div>' % (kind, text)


def lead(text):
    return '<div class="lead">%s</div>' % text


def section(text):
    return '<div class="section">%s</div>' % esc(text)


def paragraph(text, cls=""):
    return '<div class="text %s">%s</div>' % (cls, text)


def label(text):
    return '<div class="label">%s</div>' % text


def caps(chords, between=NBSP * 2):
    parts = []
    for i, chord in enumerate(chords):
        if i:
            parts.append('<span class="then">%sthen%s</span>' % (NBSP * 2, NBSP * 2))
        parts.append(between.join('<span class="cap">%s</span>' % esc(c) for c in chord))
    return between.join(parts)


def keys(chords, size="lg"):
    """The hero of the screen: the keys to press. size is lg or md."""
    return '<div class="keys %s">%s</div>' % (size, caps(chords))


def small_keys(chords):
    """Keys inside a line of text: drawn inline, so they sit centred on the line."""
    return '<span class="sm">%s</span>' % caps(chords, NBSP * 3)


def callout(kind, head, body=""):
    """A message: kind is '' (neutral), 'success', 'warning' or 'danger'."""
    return '<div class="callout %s"><span class="head">%s</span>%s</div>' % (
        kind, head, (" " + body) if body else "")


def href(name, arg=None):
    args = {"name": name}
    if arg is not None:
        args["arg"] = arg
    return "subl:sublime_tutor_action %s" % json.dumps(args)


def whole(cls, title_html, body, extra, action):
    """A card or row whose every line is a link, so a click on any of its text works.

    minihtml drops blocks inside a link, so each line holds its own link.
    """
    go = attr(href(*action))
    kind = cls.split()[0]
    lines = ['<div class="%s-title"><a class="whole" href=\'%s\'>%s</a></div>' % (kind, go, title_html),
             '<div class="%s-body"><a class="whole" href=\'%s\'>%s</a></div>' % (kind, go, body)]
    if extra:
        lines.append('<div class="%s-body"><a class="whole" href=\'%s\'>%s</a></div>' % (
            kind, go, extra))
    return "<div class='%s'>%s</div>" % (cls, "".join(lines))


def card(title_html, body, primary=False, action=None):
    if action:
        return whole("card primary" if primary else "card", title_html, body, "", action)
    return ('<div class="card%s"><div class="card-title">%s</div><div class="card-body">%s'
            '</div></div>' % (" primary" if primary else "", title_html, body))


def row(title_html, body, extra="", action=None, last=False):
    if action:
        return whole("row last" if last else "row", title_html, body, extra, action)
    return ('<div class="row"><div class="row-title">%s</div><div class="row-body">%s</div>%s'
            '</div>' % (title_html, body, extra))


def item(name, value):
    return '<div class="item"><span class="item-name">%s</span>%s</div>' % (esc(name), value)


def item_list(items):
    return '<div class="list">%s</div>' % "".join(items)


def choice(index, body, state="", clickable=True, caps=False):
    """One answer. state: "right" (the answer), "wrong" (picked, not the
    answer) or "dim" (neither); caps: the answer is keys, which need room."""
    # minihtml has no ".a.b .c" selectors: the state goes on each part
    mark = {"right": '%s<span class="mark right">&#10003;%sRight answer</span>' % (NBSP * 4, NBSP),
            "wrong": '%s<span class="mark wrong">&#10007;%sYour answer</span>' % (NBSP * 4, NBSP)
            }.get(state, "")
    if state == "dim":
        body = '<span class="faded">%s</span>' % body
    inner = '<span class="num %s">%d</span>%s%s%s' % (state, index + 1, NBSP * 3, body, mark)
    return '<div class="choice %s%s">%s</div>' % (
        state, " caps" if caps else "", link(inner, "answer", index) if clickable else inner)


def code(lines):
    return '<div class="code">%s</div>' % "".join(
        "<div>%s</div>" % _code_text(line) for line in lines)


def _cell(text, cls, width):
    if len(text) > width:
        text = text[:width - 1] + "…"
    padded = text + " " * (width - len(text))
    return '<span class="cell %s">%s</span>' % (cls, esc(padded).replace(" ", NBSP))


def columns(cols, width, gap=3):
    """Side-by-side text: cols is a list of (header_html, header_length, lines, marks).

    marks maps a row to a class, or "all" to a class for every row.
    """
    rows = ["<div>%s</div>" % (NBSP * gap).join(
        "%s%s" % (head, NBSP * max(0, width - head_len)) for head, head_len, _, _ in cols)]
    for i in range(max(len(lines) for _, _, lines, _ in cols)):
        cells = []
        for _, _, lines, marks in cols:
            text = lines[i] if i < len(lines) else ""
            cells.append(_cell(text, marks.get(i, marks.get("all", "")), width))
        rows.append("<div>%s</div>" % (NBSP * gap).join(cells))
    return '<div class="code">%s</div>' % "".join(rows)


def meter(fraction, pips=5):
    on = int(round(fraction * pips))
    return "".join('<span class="meter%s"></span>' % (" on" if i < on else "")
                   for i in range(pips))


def actions(platform, text, name):
    """The way forward: a link, and the key that does the same."""
    return '<div class="actions">%s%s<span class="hint">or press%s%s</span></div>' % (
        link(text, name), NBSP * 3, NBSP, link(small_keys([[ENTER[platform]]]), name))


def footer(*links):
    return '<div class="footer">%s</div>' % (NBSP * 5).join(links)


def page(body):
    return '<body id="sublime-tutor"><style>%s</style>%s</body>' % (STYLESHEET, body)


# ----- the before/after pictures ------------------------------------------------

CARET = "\u258f"   # where the cursor is, in a picture
LINES = ["one", "two", "three", "four"]
# skill: (lines, row, col, marks before, marks after); marks highlight rows.
# Optional extras: {"sels": …, "syntax": …, "width": …}
PICTURES = {
    "add_line_after": (LINES, 1, 1, {1: "cur"}, {2: "new"}),
    "add_line_before": (LINES, 1, 1, {1: "cur"}, {1: "new"}),
    "duplicate_line": (LINES, 1, 1, {1: "cur"}, {2: "new"}),
    "delete_line": (LINES, 1, 1, {1: "gone"}, {}),
    "swap_line_up": (LINES, 1, 1, {1: "cur"}, {0: "new"}),
    "swap_line_down": (LINES, 1, 1, {1: "cur"}, {2: "new"}),
    "join_lines": (LINES, 1, 1, {1: "cur", 2: "cur"}, {1: "new"}),
    "delete_word_back": (["git git pull"], 0, 8, {0: "cur"}, {0: "new"}),
    "delete_word_forward": (["git git pull"], 0, 3, {0: "cur"}, {0: "new"}),
    "delete_to_eol": (["port=8000  # old"], 0, 9, {0: "cur"}, {0: "new"}),
    "delete_to_bol": (["$ git pull"], 0, 2, {0: "cur"}, {0: "new"}),
    "upper_case": (["debug=false"], 0, 2, {0: "cur"}, {0: "new"}),
    "lower_case": (["IMPORT os"], 0, 2, {0: "cur"}, {0: "new"}),
    "transpose": (["retrun x"], 0, 4, {0: "cur"}, {0: "new"}),
    "indent": (["if ok:", "run()"], 1, 0, {1: "cur"}, {1: "new"}),
    "unindent": (["if ok:", "        run()"], 1, 8, {1: "cur"}, {1: "new"}),
    "indent_selection": (["if ok:", "a()", "b()"], 1, 0, {1: "cur", 2: "cur"},
                         {1: "new", 2: "new"}, {"sels": [((1, 0), (2, 3))]}),
    "toggle_comment": (["x = 1", "print(x)"], 1, 0, {1: "cur"}, {1: "new"},
                       {"syntax": "Python"}),
    "sort_lines": (["redis", "flask", "pytest"], 0, 0, {0: "cur", 1: "cur", 2: "cur"},
                   {0: "new", 1: "new", 2: "new"}),
    "wrap_lines": (["one two three four"], 0, 0, {0: "cur"}, {0: "new", 1: "new"},
                   {"width": 10}),
    "close_tag": (["<li>Home"], 0, 8, {0: "cur"}, {0: "new"}, {"syntax": "HTML"}),
}

# Selections and moves: one line of code, the cursor before, the selection or
# cursor after. skill: (lines, row, col, presses)
SELECTION_PICTURES = {
    "expand_to_line": (["a = 1", "send(x, y)", "b = 2"], 1, 3, 1),
    "expand_to_brackets": (["send(to, subject)"], 0, 8, 1),
    "expand_to_scope": (["msg = 'Welcome aboard'"], 0, 10, 1),
    "expand_smart": (["send(to, subject)"], 0, 12, 2),
    "select_all": (["a = 1", "b = 2"], 0, 2, 1),
    "goto_matching_bracket": (["send(to, x) + 1"], 0, 4, 1),
    "line_start": (["    return total"], 0, 12, 1),
    "line_end": (["    return total"], 0, 6, 1),
    "find_under_expand": (["user = get(user_id)", "log(user)"], 0, 1, 2),
    "quick_find_all": (["user = get(user_id)", "log(user)"], 0, 1, 1),
    "split_into_lines": (["a = 1", "b = 2"], 0, 0, 1),
    "column_select_down": (["a = 1", "b = 2", "c = 3"], 0, 0, 2),
    "column_select_up": (["a = 1", "b = 2", "c = 3"], 2, 0, 2),
}
PICTURE = LINES


def _spec(skill_id):
    spec = PICTURES[skill_id]
    extra = spec[5] if len(spec) > 5 else {}
    return spec[:5] + (extra,)


def picture_buffer(skill_id):
    lines, row, col, _, _, extra = _spec(skill_id)
    return edits.Buffer(lines, row, col, sels=extra.get("sels"), syntax=extra.get("syntax", ""),
                        wrap_width=extra.get("width", 0))


def _marked(line, row, sels, cursor_only):
    """A code line with the selections highlighted, or the cursor drawn."""
    marks = []
    for (r1, c1), (r2, c2) in sorted(tuple(sorted(s)) for s in sels):
        if (r1, c1) == (r2, c2):
            if r1 == row:
                marks.append((c1, c1))
        elif r1 <= row <= r2:
            start = c1 if r1 == row else 0
            end = c2 if r2 == row else len(line)
            if r2 > row or c2 > 0:
                marks.append((start, end))
    out, at = [], 0
    for start, end in marks:
        out.append(esc(line[at:start]).replace(" ", NBSP))
        if start == end:
            out.append('<span class="caret">%s</span>' % CARET)
        else:
            out.append('<span class="cell new">%s</span>' % esc(line[start:end]).replace(
                " ", NBSP))
        at = end
    out.append(esc(line[at:]).replace(" ", NBSP))
    return "".join(out) or NBSP


def _selection_picture(skill_id):
    lines, row, col, presses = SELECTION_PICTURES[skill_id]
    before = edits.Buffer(lines, row, col)
    if skill_id == "split_into_lines":
        before.sels = [((0, 0), (len(lines) - 1, len(lines[-1])))]
    after = edits.apply(skill_id, before, presses)
    rows = ['<div><span class="cell label">Before</span></div>']
    rows += ["<div>%s</div>" % _marked(l, i, before.sels, True) for i, l in enumerate(lines)]
    rows.append('<div><span class="cell label">After%s</span></div>' % (
        ", pressed %d times" % presses if presses > 1 else ""))
    rows += ["<div>%s</div>" % _marked(l, i, after.sels, False) for i, l in enumerate(lines)]
    return '<div class="code">%s</div>' % "".join(rows)


def picture(skill_id):
    """Before and after, drawn by the simulator: it can't be wrong.

    Pictures of edits inside a line show the cursor; pictures of selections
    show what ends up selected.
    """
    if skill_id in SELECTION_PICTURES:
        return _selection_picture(skill_id)
    if skill_id not in PICTURES:
        return ""
    lines, row, col, marks_before, marks_after, extra = _spec(skill_id)
    before = picture_buffer(skill_id)
    after = edits.apply(skill_id, before)
    shown = list(before.lines)
    if len(lines) == 1 and "width" not in extra:
        shown[row] = shown[row][:col] + CARET + shown[row][col:]
    width = max(11, max(len(line) for line in shown + after.lines) + 1)
    return columns([('<span class="cell label">Before</span>', 6, shown, marks_before),
                    ('<span class="cell label">After</span>', 5, after.lines, marks_after)],
                   width=width, gap=4)


# ----- screens -----------------------------------------------------------------

def render(coach):
    return page(SCREENS.get(coach.screen, _home)(coach))


def _platform(coach):
    return coach.shortcuts.platform


def _enter(coach):
    return small_keys([[ENTER[_platform(coach)]]])


def _track_name(coach):
    for key, name, _ in drills.TRACKS:
        if key == coach.track:
            return name
    return ""


def _welcome(coach):
    out = [title("What do you work on most?"),
           lead("Exercises use real files from that kind of work, so what you practise is what "
                "you do every day. You can change it any time."),
           '<div class="choices">']
    for i, (_, name, about) in enumerate(drills.TRACKS):
        out.append(choice(i, '<span class="strong">%s</span>%s<span class="hint">%s</span>' % (
            esc(name), NBSP * 2, rich(about))))
    out.append("</div>")
    out.append(paragraph("Press 1 to 4, or click one.", "muted small"))
    return "".join(out)


def _home(coach):
    p = coach.progress
    out = [title("Learn Sublime Text by pressing the keys."),
           lead("Short exercises on real files. The coach watches what you do, tells you how it "
                "went, and brings each shortcut back until it sticks.")]
    resume = coach._resume_point()
    if resume:
        ch = course.chapter(resume["chapter"])
        where = {"quiz": "the quiz", "challenge": "the challenge"}.get(
            resume.get("phase"), "step %d of %d" % (resume.get("step", 0) + 1, len(ch.skills)))
        out.append(card("Continue " + esc(ch.title),
                        "Chapter %d, %s. Press %s to carry on." % (ch.number, where,
                                                                  _enter(coach)),
                        primary=True, action=("continue",)))
    due = leitner.due(p, p["chapters_done"], coach.day)
    if coach.learnt_skills():
        review = ("%d question%s due. Recalling a shortcut just before you'd forget it is what "
                  "makes it stick." % (len(due), "" if len(due) == 1 else "s")) if due else \
            "Nothing due right now. Come back tomorrow."
        if due and not resume:
            out.append(card("Review", review, primary=True, action=("review",)))
        else:
            out.append(row("Review", review, action=("review",)))
        out.append(row("Practice",
                       "Endless questions on what you have learnt, your weakest shortcuts first.",
                       action=("practice",)))
    out.append(section("Chapters"))
    upnext = coach.next_chapter()
    for ch in course.CHAPTERS:
        record = p["chapters"].get(ch.id, {})
        extra = ""
        if record.get("done"):
            strengths = [leitner.strength(p, s.id, course.formats(s.id)) for s in ch.skills]
            extra = '%s%sStrength' % (
                meter(sum(strengths) / len(strengths), 10), NBSP * 2)
        # Where to start, unless the Continue card already says so
        tag = '%s<span class="tag">Next</span>' % (NBSP * 2) \
            if not resume and not record.get("done") and ch is upnext else ""
        # A space after the number, so 10 doesn't touch its title in a wide font
        out.append(row('<span class="num chapter-num">%d</span>%s%s%s<span class="hint">%d '
                       'shortcuts, about %d minutes</span>%s' % (
                           ch.number, NBSP, esc(ch.title), NBSP * 3,
                           len(ch.skills), ch.minutes, tag),
                       esc(ch.summary), extra, action=("chapter", ch.id),
                       last=ch is course.CHAPTERS[-1]))
    if course.UPCOMING:
        out.append(section("Coming next"))
    for i, (name, summary) in enumerate(course.UPCOMING):
        out.append(paragraph('%d%s<span class="strong">%s</span>%s%s' % (
            len(course.CHAPTERS) + i + 1, NBSP * 3, esc(name), NBSP * 2, esc(summary)),
            "muted small"))
    stats = p["stats"]
    total = stats["keyboard"] + stats["other"]
    keyboard = ("%d%% of your exercises done with the keyboard. " % round(
        100.0 * stats["keyboard"] / total)) if total >= 5 else ""
    out.append(footer("%sExercises use %s files. %s" % (
        esc(keyboard), esc(_track_name(coach)), link("Change", "track", cls="go"))))
    return "".join(out)


def _intro(coach):
    ch = coach.chapter
    out = [header("Chapter %d" % ch.number),
           title(esc(ch.title), "display"),
           lead(esc(ch.summary))]
    out.extend(paragraph(esc(t)) for t in ch.intro)
    out.append(section("You'll learn"))
    out.append(item_list([item(s.title, small_keys(coach.shortcuts.caps(s.id)))
                          for s in ch.skills]))
    finale = "a speed round" if ch.challenge == "speed" else "a short challenge"
    out.append(paragraph("Then a quiz and %s. About %d minutes." % (finale, ch.minutes),
                         "muted small"))
    out.append(actions(_platform(coach), "Start", "next"))
    out.append(footer(link("Home", "home")))
    return "".join(out)


def _step_states(coach):
    states = []
    for i in range(len(coach.chapter.skills)):
        done = i < coach.step_index or (i == coach.step_index and coach.step_done)
        states.append("done" if done else "now" if i == coach.step_index else "")
    return states + ["", ""]


def _feedback(coach):
    fb = coach.feedback
    if not fb:
        return ""
    kind = fb["kind"]
    undo = small_keys(coach.shortcuts.caps(UNDO))
    if kind == "hand":
        return callout("warning", "Right result, but by hand.",
                       "The point is the shortcut: %s and try it with the keys."
                       % link("reset the file", "reset"))
    if kind == "progress" and fb.get("left"):
        return callout("", "Good, keep going.", "%d more." % fb["left"])
    # Windows hasn't been played with real key presses: say so, and how to move on
    untried = (" Sublime Tutor hasn't been tried on Windows with real key presses yet: if the "
               "shortcut doesn't work here, %s and %s." % (link("skip it", "skip"),
                                                          link("tell us", "report"))
               if getattr(coach, "forgiving", False) and _platform(coach) == "windows" else "")
    if kind == "wrong":
        other, _ = course.skill(fb["skill"])
        return callout("danger", "That was %s." % esc(other.title.lower()),
                       "Press %s to undo it, then try again.%s" % (undo, untried))
    if kind == "off":
        return callout("", "Not quite.", "Press %s to undo, or %s.%s" % (
            undo, link("reset the file", "reset"), untried))
    return ""


def _done_line(fb, done, after=""):
    """('Nice.', 'Line added in 1.4 s, with the keyboard. New best!')"""
    fb = fb or {}
    body = []
    if fb.get("seconds") is not None:
        body.append("%s in %.1f s%s." % (esc(done), fb["seconds"],
                                         ", with the keyboard" if fb.get("keyed") else ""))
    if fb.get("best"):
        body.append('<span class="accent">New best!</span>')
    if after:
        body.append(esc(after))
    return esc(fb.get("praise") or done + "."), " ".join(body)


def _step(coach):
    s = coach.skill
    ch = coach.chapter
    chords = coach.shortcuts.caps(s.id)
    out = [header("%s, step %d of %d" % (ch.title, coach.step_index + 1, len(ch.skills)),
                  _step_states(coach)),
           title(esc(s.title)),
           lead(rich(s.action))]
    if coach.step_done:
        fb = coach.feedback or {}
        last = (" in %.1f s" % fb["seconds"]) if fb.get("seconds") is not None else ""
        out.append(keys(chords, "lg"))
        out.append(callout("success", "Three for three.", "The last one from memory%s%s.%s" % (
            last, ", with the keys shown" if coach.hinted else "",
            ' <span class="accent">New best!</span>' if fb.get("best") else "")))
        out.append(section("Why it's worth it"))
        out.append(paragraph(rich(s.why)))
        out.append(section("A good habit"))
        out.append(paragraph(rich(s.habit)))
        out.append(actions(_platform(coach), "Next", "next"))
        out.append(footer(link("Home", "home")))
        return "".join(out)
    out.append(picture(s.id))
    # The keys come before the task: tasks quote code of any length, and the
    # keys stay put from one exercise to the next. The same size whenever
    # they show; the third exercise, from memory, hides them unless asked
    also = [coach.shortcuts.caps(a) for a in s.alternates if coach.shortcuts.keys(a)]
    if coach.rep < 2 or coach.hinted:
        out.append(keys(chords, "lg"))
    for aside in (s.clash_for(_platform(coach)), s.note_for(_platform(coach))):
        if aside and (coach.rep < 2 or coach.hinted):
            out.append(paragraph(rich(aside), "muted small"))
    if also and (coach.rep < 2 or coach.hinted):
        out.append(paragraph("Also works: %s" % ("%sor%s" % (NBSP * 2, NBSP * 2)).join(
            small_keys(a) for a in also), "muted small"))
    if coach.rep == 2 and not coach.hinted:
        hook = ('<br><span class="muted">%s</span>' % rich(s.hint_for(_platform(coach)))) \
            if getattr(coach, "show_hook", False) else ""
        out.append(callout("", "From memory now.",
                           "Press the keys without looking. Stuck? %s, or %s.%s" % (
                               link("Get a memory hook", "hook"),
                               link("show the keys", "hint"), hook)))
    states = ["done" if i < coach.rep or (i == coach.rep and coach.rep_done) else
              "now" if i == coach.rep else "" for i in range(3)]
    out.append(label('<span class="small-pills">%s</span>%sExercise %d of 3' % (
        pills(states), NBSP, coach.rep + 1)))
    out.append(paragraph(rich(coach.drill.task), "task"))
    if coach.rep_done:
        head, body = _done_line(coach.feedback, s.done, "Here comes the next one.")
        out.append(callout("success", head, body))
    else:
        out.append(_feedback(coach))
    out.append(footer(link("Reset", "reset"), link("Skip", "skip"), link("Home", "home"),
                      link("Report a problem", "report")))
    return "".join(out)


def _runner_crumb(coach):
    r = coach.runner
    n, i = len(r["items"]), r["index"] + 1
    return {"warmup": "Warm-up from earlier chapters, %d of %d" % (i, n),
            "quiz": "%s quiz, question %d of %d" % (
                coach.chapter.title if coach.chapter else "", i, n),
            "review": "Review, question %d of %d" % (i, n),
            "speed": "%s speed round, %d of %d" % (
                coach.chapter.title if coach.chapter else "", i, n)}.get(r["kind"],
                                                             "Practice, question %d" % i)


def _runner_states(coach):
    r = coach.runner
    states = []
    for i in range(len(r["items"])):
        if i < len(r["results"]):
            states.append("right" if r["results"][i][1] else "wrong")
        else:
            states.append("now" if i == r["index"] else "")
    return states


def _streak(coach):
    n = coach.runner["streak"]
    return ' <span class="accent">%d in a row.</span>' % n if n >= 3 else ""


def _predict_choices(q, answered):
    """Four results in two panels of two, side by side."""
    width = max(max(len(line) for line in c["lines"]) for c in q.choices) + 1
    width = min(max(width, 8), 26)
    panels = []
    for pair in ((0, 1), (2, 3)):
        cols = []
        for i in pair:
            state = ""
            if answered:
                state = "right" if i == q.correct else \
                    "wrong" if i == answered["chosen"] else "dim"
            head = '<span class="num">%d</span>' % (i + 1)
            if state in ("right", "wrong"):
                head += '%s<span class="mark %s">%s</span>' % (
                    NBSP, state, "&#10003;" if state == "right" else "&#10007;")
            cols.append((head if answered else link(head, "answer", i), 1,
                         q.choices[i]["lines"], {"all": state}))
        panels.append(columns(cols, width, gap=4))
    return "".join(panels)


def _runner(coach):
    q = coach.question
    answered = coach.answered
    out = [header(_runner_crumb(coach), _runner_states(coach))]
    speed = coach.screen == "speed"
    if q.format == "do":
        out.append(title("Go" if speed else "Show me", "question"))
        out.append(paragraph(rich(q.prompt), "task"))
        if coach.hinted or (answered and not speed):
            out.append(keys(coach.shortcuts.caps(q.skill), "md"))
        if not answered:
            out.append(paragraph(
                "As fast as you can: the clock is running." if speed else
                "The file is open on the left. Use the shortcut, no menus. %s"
                % link("Show the keys", "hint"), "muted"))
            out.append(_feedback(coach))
        elif answered["correct"]:
            sk, _ = course.skill(q.skill)
            head, body = _done_line(dict(coach.feedback or {}, praise="Right."), sk.done)
            out.append(callout("success", head, body + _streak(coach)))
        else:
            out.append(callout("warning", "Done, with the keys shown.",
                               "It comes back soon, so you can try it from memory."))
    else:
        out.append(title(esc(q.prompt), "question"))
        if q.format in ("action", "predict"):
            out.append(keys(coach.shortcuts.caps(q.skill),
                            "lg" if q.format == "action" else "md"))
        if q.format == "predict":
            out.append(_predict_choices(q, answered))
        else:
            out.append('<div class="choices">')
            for i, c in enumerate(q.choices):
                state = ""
                if answered:
                    state = "right" if i == q.correct else \
                        "wrong" if i == answered["chosen"] else "dim"
                body = small_keys(c["caps"]) if "caps" in c else esc(c["text"])
                out.append(choice(i, body, state, clickable=not answered, caps="caps" in c))
            out.append("</div>")
        if not answered:
            out.append(paragraph("Press 1 to 4, or click an answer.", "muted small"))
        elif answered["correct"]:
            out.append(callout("success", "Right.", esc(q.explain) + _streak(coach)))
        else:
            out.append(callout("danger", "Not this time.",
                               "%s It comes back soon." % esc(q.explain)))
    if answered and not speed:
        out.append(actions(_platform(coach), "Next", "next"))
    out.append(footer(link("Skip", "skip"), link("Home", "home"),
                      link("Report a problem", "report")))
    return "".join(out)


def _challenge(coach):
    ch = coach.challenge
    out = [header("%s, challenge" % coach.chapter.title),
           title("Tidy up %s" % rich(drills.code(ch["file"]))),
           lead("Make the file on the left look like this, with the shortcuts from this "
                "chapter."),
           code(ch["target"].lines),
           section("What needs doing")]
    out.extend(paragraph(rich(t), "muted") for t in ch["tasks"])
    if coach.challenge_done:
        par = ch["par"]
        verdict = ("right on par" if coach.used == par else
                   "under par" if coach.used < par else "par is %d" % par)
        out.append(callout("success", "Tidy.", "%d shortcuts, %s." % (coach.used, verdict)))
        out.append(actions(_platform(coach), "See how you did", "next"))
    else:
        out.append(paragraph("Shortcuts used: %d. Par is %d." % (coach.used, ch["par"]),
                             "muted small"))
    out.append(footer(link("Reset", "reset"), link("Skip", "skip"), link("Home", "home"),
                      link("Report a problem", "report")))
    return "".join(out)


def _summary(coach):
    ch = coach.chapter
    p = coach.progress
    record = p["chapters"].get(ch.id, {})
    out = [header("Chapter %d done" % ch.number),
           title("%d of %d" % (record.get("right", 0), record.get("asked", 0)), "display"),
           lead("quiz questions right"),
           section("How well you know them"),
           item_list([item(s.title, meter(leitner.strength(p, s.id, course.formats(s.id))))
                      for s in ch.skills])]
    seconds = getattr(coach, "round_seconds", None)
    if seconds is not None:
        out.append(section("Speed round"))
        out.append(paragraph("%d shortcuts in %.1f seconds.%s" % (
            len(ch.skills), seconds, ' <span class="accent">Your best yet!</span>'
            if getattr(coach, "round_best", False) else " Your best is %.1f." %
            record.get("best_round", seconds))))
    soon = len(leitner.due(p, p["chapters_done"], coach.day + 1))
    if all(p["chapters"].get(c.id, {}).get("done") for c in course.CHAPTERS):
        out.append(callout("success", "That's the whole course.",
                           "You've learnt all %d shortcuts. Review brings each one back just "
                           "before you'd forget it, and Practice asks about your weakest ones "
                           "whenever you like." % sum(len(c.skills) for c in course.CHAPTERS)))
    out.append(section("What happens next"))
    out.append(paragraph("%d question%s come%s back tomorrow, the ones you're least sure of "
                         "first. Each time you get one right, it waits longer before it comes "
                         "back." % (soon, "" if soon == 1 else "s", "s" if soon == 1 else "")))
    out.append(paragraph("Now take a five-minute break. Stepping away lets the new shortcuts "
                         "settle, and they stick better than if you rush on."))
    out.append(actions(_platform(coach), "Home", "next"))
    return "".join(out)


def _message(heading, text, go="Home"):
    def draw(coach):
        return title(esc(heading)) + lead(esc(text)) + actions(_platform(coach), go, "next")
    return draw


# ----- the practice file's message ------------------------------------------------

PLACEHOLDER_CSS = """
body { margin: 0; padding: 0; font-family: system; color: var(--foreground); }
.box { padding: 3rem 2.25rem; line-height: 2.2; }
.say { font-size: 1.2rem; color: color(var(--foreground) alpha(0.6)); }
.cap { display: inline; font-family: system; font-weight: bold; font-size: 1.05rem;
       padding: 0.2rem 0.6rem; border-radius: 0.38rem; color: var(--foreground);
       background-color: color(var(--background) blend(var(--foreground) 86%));
       border-bottom: 0.16rem solid color(var(--background) blend(var(--foreground) 66%)); }
"""


def _cap(text):
    return '%s<span class="cap">%s</span>%s' % (NBSP, esc(text), NBSP)


def placeholder(coach, phase):
    """What the empty practice file says, so the left side always helps."""
    enter = _cap(ENTER[_platform(coach)])
    if phase == "answer":
        text = "Answer in the coach: press%s" % "".join(_cap(n) for n in "1234")
    elif coach.screen == "home":
        text = "Press%sto %s" % (enter, "carry on where you left off"
                                 if coach._resume_point() else
                                 "start chapter %d" % coach.next_chapter().number)
    elif phase == "next":
        text = "Press%sto go on" % enter
    else:
        text = "The coach is on the right."
    return ('<body id="sublime-tutor-message"><style>%s</style><div class="box">'
            '<span class="say">%s</span></div></body>' % (PLACEHOLDER_CSS, text))


SCREENS = {
    "welcome": _welcome,
    "home": _home,
    "intro": _intro,
    "step": _step,
    "warmup": _runner,
    "quiz": _runner,
    "review": _runner,
    "practice": _runner,
    "speed": _runner,
    "challenge": _challenge,
    "summary": _summary,
    "review_done": _message("Review done", "Everything due is reviewed. The ones you missed come "
                            "back first next time."),
    "nothing_due": _message("Nothing to review", "You're all caught up. Practise instead, or "
                            "come back tomorrow."),
    "nothing_learnt": _message("Nothing to practise yet", "Finish a chapter first, then practise "
                               "its shortcuts here."),
}
