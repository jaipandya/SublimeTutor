"""The coach panel's HTML. Pure Python.

Sublime Text draws it with minihtml, a small subset of HTML and CSS. Colours
come from the user's colour scheme (var(--foreground), var(--greenish) and
so on), so the coach fits light and dark schemes alike. The one bold element
is the keycaps; everything around them stays quiet.
"""
import html
import json

from . import course, edits, leitner, questions

CSS = """
html { background-color: var(--background); }
body { margin: 0; padding: 1.4rem 1.8rem 2rem 1.8rem; color: var(--foreground);
       font-family: system; font-size: 1rem; line-height: 1.5; }
a { color: var(--orangish); text-decoration: none; }
p { margin: 0 0 0.8rem 0; }
h1 { font-size: 1.9rem; font-weight: bold; margin: 0.2rem 0 0.3rem 0; line-height: 1.2; }
h2 { font-size: 1.15rem; font-weight: bold; margin: 1.4rem 0 0.5rem 0; }
.crumb { color: color(var(--foreground) alpha(0.6)); font-size: 0.9rem; margin: 0 0 0.5rem 0; }
.lead { font-size: 1.1rem; margin: 0 0 1rem 0; }
.muted { color: color(var(--foreground) alpha(0.6)); }
.small { font-size: 0.9rem; }

.bar { margin: 0 0 1.2rem 0; }
.seg { font-size: 0.35rem; line-height: 0.35rem; padding: 0 0.95rem; margin-right: 0.25rem;
       border-radius: 0.2rem; background-color: color(var(--foreground) alpha(0.13)); }
.seg.done { background-color: var(--orangish); }
.seg.now { background-color: color(var(--orangish) alpha(0.45)); }
.seg.right { background-color: var(--greenish); }
.seg.wrong { background-color: var(--redish); }

.keys { margin: 0.9rem 0 1.1rem 0; }
.cap { font-family: system; font-weight: bold; padding: 0.35rem 0.75rem; margin-right: 0.35rem; border-radius: 0.45rem;
       color: var(--foreground);
       background-color: color(var(--background) blend(var(--foreground) 84%));
       border-bottom: 0.22rem solid color(var(--background) blend(var(--foreground) 62%)); }
.hero .cap { font-size: 1.7rem; padding: 0.45rem 1.05rem; border-radius: 0.6rem; }
.mid .cap { font-size: 1.15rem; }
.tiny .cap { font-size: 0.85rem; padding: 0.1rem 0.45rem; border-bottom-width: 0.14rem;
             margin-right: 0.2rem; }
.then { margin: 0 0.5rem 0 0.2rem; color: color(var(--foreground) alpha(0.6)); }

.task { font-size: 1.1rem; margin: 0.4rem 0 0.8rem 0; }
.reps { margin: 0 0 0.3rem 0; color: color(var(--foreground) alpha(0.6)); font-size: 0.9rem; }

.pics { margin: 0.8rem 0 1rem 0; }
.cell { border-radius: 0.2rem; }
.cell.label { color: color(var(--foreground) alpha(0.55)); }
.cell.cur { background-color: color(var(--orangish) alpha(0.25)); }
.cell.new { background-color: color(var(--greenish) alpha(0.3)); }
.cell.gone { background-color: color(var(--redish) alpha(0.22));
             color: color(var(--foreground) alpha(0.55)); }
.code { font-family: monospace, Menlo, Consolas, "DejaVu Sans Mono"; font-size: 0.9rem; padding: 0.55rem 0.7rem; border-radius: 0.45rem;
        background-color: color(var(--background) blend(var(--foreground) 93%)); }
.ln { padding: 0 0.3rem; border-radius: 0.2rem; }
.ln.cur { background-color: color(var(--orangish) alpha(0.22)); }
.ln.new { background-color: color(var(--greenish) alpha(0.28)); }
.ln.gone { color: color(var(--foreground) alpha(0.35)); text-decoration: line-through; }

.note { padding: 0.7rem 1rem; border-radius: 0.5rem; margin: 0.8rem 0;
        background-color: color(var(--background) blend(var(--foreground) 93%)); }
.note.good { background-color: color(var(--greenish) alpha(0.16)); }
.note.bad { background-color: color(var(--redish) alpha(0.16)); }
.note.warn { background-color: color(var(--yellowish) alpha(0.16)); }
.note .head { font-weight: bold; }
.best { font-weight: bold; color: var(--orangish); }
.streak { color: var(--orangish); font-weight: bold; }
.good .head { color: var(--greenish); }
.bad .head { color: var(--redish); }
.warn .head { color: var(--yellowish); }

.choice { padding: 0.55rem 0.8rem; margin: 0 0 0.45rem 0; border-radius: 0.5rem;
          background-color: color(var(--background) blend(var(--foreground) 94%)); }
.choice.right { background-color: color(var(--greenish) alpha(0.2)); }
.choice.wrong { background-color: color(var(--redish) alpha(0.2)); }
.choice.dim { color: color(var(--foreground) alpha(0.5)); }
.num { font-weight: bold; color: var(--orangish); margin-right: 0.6rem; }
.choice a { color: var(--foreground); }
.grid .choice { display: inline-block; width: 13.5rem; vertical-align: top; margin-right: 0.6rem; }

.row { padding: 0.75rem 1rem; margin: 0 0 0.55rem 0; border-radius: 0.55rem;
       background-color: color(var(--background) blend(var(--foreground) 94%)); }
.row.main { background-color: color(var(--orangish) alpha(0.14)); }
.row .title { font-weight: bold; font-size: 1.05rem; }
.row a.title { color: var(--foreground); }
.row.later { color: color(var(--foreground) alpha(0.45)); }
.n { font-weight: bold; color: var(--orangish); margin-right: 0.5rem; }
.later .n { color: color(var(--foreground) alpha(0.35)); }

.meter { font-size: 0.3rem; line-height: 0.3rem; padding: 0 0.45rem; margin-right: 0.15rem;
         border-radius: 0.15rem; background-color: color(var(--foreground) alpha(0.13)); }
.meter.on { background-color: var(--greenish); }
.skill { margin: 0 0 0.6rem 0; }
.skill .name { display: inline-block; width: 11rem; }

.go { margin: 1.2rem 0 0.4rem 0; }
.go a { font-weight: bold; font-size: 1.05rem; }
.foot { margin-top: 1.6rem; font-size: 0.9rem; }
.foot a { margin-right: 1.1rem; color: color(var(--foreground) alpha(0.65)); }
.big { font-size: 2.6rem; font-weight: bold; line-height: 1.1; }
"""

ENTER = {"osx": "Return", "windows": "Enter", "linux": "Enter"}
UNDO = "undo"


def esc(text):
    """Text for minihtml: <, > and & escaped. Quotes stay as they are."""
    return html.escape(text, quote=False)


def attr(text):
    """A value for a single-quoted attribute."""
    return html.escape(text, quote=False).replace("'", "&apos;").replace('"', "&quot;")


def link(text, name, arg=None, cls=None):
    args = {"name": name}
    if arg is not None:
        args["arg"] = arg
    href = "subl:sublime_tutor_action %s" % json.dumps(args)
    klass = ' class="%s"' % cls if cls else ""
    return "<a%s href='%s'>%s</a>" % (klass, attr(href), text)


def caps_html(chords, size="hero"):
    parts = []
    for i, chord in enumerate(chords):
        if i:
            parts.append('<span class="then">then</span>')
        parts.append("&nbsp;".join('<span class="cap">%s</span>' % esc(c) for c in chord))
    return '<div class="keys %s">%s</div>' % (size, "&nbsp;".join(parts))


def inline_caps(chords):
    out = []
    for chord in chords:
        out.append("&nbsp;".join('<span class="cap">%s</span>' % esc(c) for c in chord))
    return '<span class="tiny">%s</span>' % "&nbsp;&nbsp;".join(out)


def enter_cap(platform):
    return '<span class="tiny"><span class="cap">%s</span></span>' % ENTER[platform]


def segments(states):
    """A progress bar: one segment per item, 'done', 'now', 'right', 'wrong' or ''."""
    return '<div class="bar">%s</div>' % "".join(
        '<span class="seg %s">&nbsp;</span>' % s for s in states)


def meter(fraction, pips=5):
    on = int(round(fraction * pips))
    return "".join('<span class="meter%s">&nbsp;</span>' % (" on" if i < on else "")
                   for i in range(pips))


def code_block(lines, cur=None, new=(), gone=()):
    rows = []
    for i, line in enumerate(lines):
        cls = "cur" if i == cur else "new" if i in new else "gone" if i in gone else ""
        text = esc(line).replace(" ", "&nbsp;") or "&nbsp;"
        rows.append('<div class="ln %s">%s</div>' % (cls, text))
    return '<div class="code">%s</div>' % "".join(rows)


# Sample lines for the before/after pictures
PICTURE = ["one", "two", "three", "four"]

# Which lines each picture highlights: (before: cursor/gone rows, after: new/moved rows)
PICTURE_MARKS = {
    "add_line_after": ({"cur": [1]}, {"new": [2]}),
    "add_line_before": ({"cur": [1]}, {"new": [1]}),
    "duplicate_line": ({"cur": [1]}, {"new": [2]}),
    "delete_line": ({"gone": [1]}, {}),
    "swap_line_up": ({"cur": [1]}, {"new": [0]}),
    "swap_line_down": ({"cur": [1]}, {"new": [2]}),
    "join_lines": ({"cur": [1, 2]}, {"new": [1]}),
}
CELL = 12  # characters per column


def _cell(text, cls):
    padded = text + " " * (CELL - len(text))
    return '<span class="cell %s">%s</span>' % (cls, esc(padded).replace(" ", "&nbsp;"))


def picture(skill_id):
    """Before and after, side by side, drawn by the simulator: it can't be wrong."""
    before = edits.Buffer(PICTURE, 1, 1)
    after = edits.apply(skill_id, before)
    marks_before, marks_after = PICTURE_MARKS[skill_id]

    def cls(marks, i):
        for name, rows in marks.items():
            if i in rows:
                return name
        return ""
    rows = ['<div class="ln">%s&nbsp;&nbsp;&nbsp;&nbsp;%s</div>' % (
        _cell("Before", "label"), _cell("After", "label"))]
    for i in range(max(len(before.lines), len(after.lines))):
        left = _cell(before.lines[i], cls(marks_before, i)) if i < len(before.lines) \
            else _cell("", "")
        right = _cell(after.lines[i], cls(marks_after, i)) if i < len(after.lines) \
            else _cell("", "")
        arrow = "&nbsp;\u2192&nbsp;&nbsp;" if i == 1 else "&nbsp;&nbsp;&nbsp;&nbsp;"
        rows.append('<div class="ln">%s%s%s</div>' % (left, arrow, right))
    return '<div class="pics"><div class="code">%s</div></div>' % "".join(rows)


def foot(*links):
    return '<div class="foot">%s</div>' % "&nbsp;&nbsp;&nbsp;&nbsp;".join(links)


def page(body):
    return '<body id="sublime-tutor"><style>%s</style>%s</body>' % (CSS, body)


# ----- screens -----------------------------------------------------------------

def render(coach):
    screen = coach.screen
    fn = SCREENS.get(screen, _home)
    return page(fn(coach))


def _platform(coach):
    return coach.shortcuts.platform


def _home(coach):
    p = coach.progress
    out = ['<p class="crumb">Sublime Tutor</p>',
           '<h1>Learn Sublime Text by pressing the keys.</h1>',
           '<p class="lead muted">Short exercises on real text. The coach watches, tells you how '
           'it went, and brings each shortcut back until it sticks.</p>']
    resume = coach._resume_point()
    if resume:
        ch = course.chapter(resume["chapter"])
        where = {"quiz": "the quiz", "challenge": "the challenge"}.get(
            resume.get("phase"),
            "step %d of %d" % (resume.get("step", 0) + 1, len(ch.skills)))
        out.append('<div class="row main"><div>%s</div><div class="muted small">Chapter %d, %s. '
                   'Press %s to carry on.</div></div>' % (
                       link("Continue " + esc(ch.title), "continue", cls="title"), ch.number,
                       where, enter_cap(_platform(coach))))
    due = leitner.due(p, p["chapters_done"], coach.day)
    learnt = coach.learnt_skills()
    if learnt:
        out.append('<div class="row%s"><div>%s</div><div class="muted small">%s</div></div>' % (
            " main" if due and not resume else "",
            link("Review", "review", cls="title"),
            ("%d question%s due. Recalling a shortcut just before you'd forget it is what makes "
             "it stick." % (len(due), "" if len(due) == 1 else "s")) if due else
            "Nothing due right now. Come back tomorrow."))
        out.append('<div class="row"><div>%s</div><div class="muted small">Endless questions on '
                   'what you have learnt, your weakest shortcuts first.</div></div>'
                   % link("Practice", "practice", cls="title"))
    out.append("<h2>Chapters</h2>")
    for ch in course.CHAPTERS:
        record = p["chapters"].get(ch.id, {})
        status = ""
        if record.get("done"):
            strengths = [leitner.strength(p, s.id, questions.FORMATS) for s in ch.skills]
            status = '<div class="small" style="margin-top: 0.3rem;">%s <span class="muted">' \
                     'Strength</span></div>' % meter(sum(strengths) / len(strengths), 10)
        out.append('<div class="row"><div><span class="n">%d&nbsp;&nbsp;</span>%s <span class="muted small">'
                   '%d shortcuts, about %d minutes</span></div><div class="muted small">%s</div>%s'
                   '</div>' % (ch.number, link(esc(ch.title), "chapter", ch.id, cls="title"),
                               len(ch.skills), ch.minutes, esc(ch.summary), status))
    for i, (title, summary) in enumerate(course.UPCOMING):
        out.append('<div class="row later"><div><span class="n">%d&nbsp;&nbsp;</span><span class="title">%s'
                   '</span> <span class="small">Coming soon</span></div><div class="small">%s</div>'
                   '</div>' % (len(course.CHAPTERS) + i + 1, esc(title), esc(summary)))
    stats = p["stats"]
    total = stats["keyboard"] + stats["other"]
    if total >= 5:
        out.append('<p class="muted small" style="margin-top: 1rem;">%d%% of your exercises done '
                   'with the keyboard.</p>' % round(100.0 * stats["keyboard"] / total))
    return "".join(out)


def _intro(coach):
    ch = coach.chapter
    platform = _platform(coach)
    out = ['<p class="crumb">Chapter %d</p>' % ch.number,
           '<div class="big">%s</div>' % esc(ch.title),
           '<p class="lead" style="margin-top: 0.6rem;">%s</p>' % esc(ch.summary)]
    out.extend("<p>%s</p>" % esc(t) for t in ch.intro)
    out.append("<h2>You'll learn</h2>")
    for s in ch.skills:
        out.append('<div class="skill"><span class="name">%s</span>%s</div>' % (
            esc(s.title), inline_caps(coach.shortcuts.caps(s.id))))
    out.append('<p class="muted small" style="margin-top: 1rem;">Then a quiz and a short '
               'challenge. About %d minutes.</p>' % ch.minutes)
    out.append('<div class="go">%s <span class="muted small">or press %s</span></div>' % (
        link("Start", "next"), enter_cap(platform)))
    out.append(foot(link("Home", "home")))
    return "".join(out)


def _step_bar(coach):
    n = len(coach.chapter.skills)
    states = []
    for i in range(n):
        states.append("done" if i < coach.step_index or (i == coach.step_index and coach.step_done)
                      else "now" if i == coach.step_index else "")
    return segments(states + ["", ""])


def _feedback(coach, expected_skill=None):
    fb = coach.feedback
    platform = _platform(coach)
    if not fb:
        return ""
    kind = fb["kind"]
    if kind == "good":
        how = ""
        if fb.get("keyed") is True:
            how = " With the keyboard."
        elif fb.get("keyed") is False:
            how = " Next time, try it with the keys."
        return ""  if coach.screen == "step" and not how else \
            '<div class="note good"><span class="head">Done.</span>%s</div>' % esc(how)
    if kind == "hand":
        return ('<div class="note warn"><span class="head">Right result, but by hand.</span> '
                'The point is the shortcut: %s and try it with the keys.</div>'
                % link("reset the text", "reset"))
    if kind == "progress":
        left = fb.get("left")
        if left:
            return ('<div class="note"><span class="head">Good, keep going.</span> %d more.</div>'
                    % left)
        return ""
    if kind == "wrong":
        other, _ = course.skill(fb["skill"])
        undo = coach.shortcuts.caps(UNDO)
        return ('<div class="note bad"><span class="head">That was %s.</span> Press %s to undo '
                'it, then try again.</div>' % (esc(other.title.lower()), inline_caps(undo)))
    if kind == "off":
        undo = coach.shortcuts.caps(UNDO)
        return ('<div class="note"><span class="head">Not quite.</span> Press %s to undo, or %s.'
                '</div>' % (inline_caps(undo), link("reset the text", "reset")))
    if kind == "hint":
        return ""
    return ""


def _done_line(fb, done, after=""):
    """'Line added in 1.4 s, with the keyboard. New best!' and what's next."""
    fb = fb or {}
    parts = ['<span class="head">%s</span>' % esc(fb.get("praise") or done + ".")]
    timing = ""
    if fb.get("seconds") is not None:
        timing = " %s in %.1f s" % (esc(done), fb["seconds"])
        if fb.get("keyed") is True:
            timing += ", with the keyboard"
        timing += "."
    parts.append(timing)
    if fb.get("best"):
        parts.append(' <span class="best">New best!</span>')
    if after:
        parts.append(" " + esc(after))
    return "".join(parts)


def _step(coach):
    s = coach.skill
    ch = coach.chapter
    platform = _platform(coach)
    caps = coach.shortcuts.caps(s.id)
    out = ['<p class="crumb">%s, step %d of %d</p>' % (esc(ch.title), coach.step_index + 1,
                                                        len(ch.skills)),
           _step_bar(coach),
           "<h1>%s</h1>" % esc(s.title),
           '<p class="lead">%s</p>' % esc(s.action)]
    if coach.step_done:
        out.append(caps_html(caps, "mid"))
        fb = coach.feedback or {}
        last = (" in %.1f s" % fb["seconds"]) if fb.get("seconds") is not None else ""
        out.append('<div class="note good"><span class="head">Three for three.</span> '
                   'The last one from memory%s%s.%s</div>' % (
                       last, "" if not coach.hinted else ", with the keys shown",
                       ' <span class="best">New best!</span>' if fb.get("best") else ""))
        out.append("<h2>Why it's worth it</h2><p>%s</p>" % esc(s.why))
        out.append("<h2>A good habit</h2><p>%s</p>" % esc(s.habit))
        out.append('<div class="go">%s <span class="muted small">or press %s</span></div>' % (
            link("Next", "next"), enter_cap(platform)))
        out.append(foot(link("Home", "home")))
        return "".join(out)
    out.append(picture(s.id))
    if coach.rep == 0:
        out.append(caps_html(caps, "hero"))
    elif coach.rep == 1:
        out.append(caps_html(caps, "mid"))
    elif coach.hinted:
        out.append(caps_html(caps, "mid"))
    else:
        out.append('<div class="note"><span class="head">From memory now.</span> Press the keys '
                   'without looking. Stuck? %s, or %s.</div>' % (
                       link("A memory hook", "hook"), link("show the keys", "hint")))
    if getattr(coach, "show_hook", False) and coach.rep == 2 and not coach.hinted:
        out.append('<p class="muted">%s</p>' % esc(s.hint))
    dots = "".join("●" if i < coach.rep or (i == coach.rep and coach.rep_done) else
                   "○" for i in range(3))
    out.append('<p class="reps">Exercise %d of 3 &nbsp;%s</p>' % (coach.rep + 1, dots))
    out.append('<p class="task">%s</p>' % esc(coach.drill.task))
    if coach.rep_done:
        out.append('<div class="note good">%s</div>' % _done_line(coach.feedback, s.done,
                                                               "Here comes the next one."))
    else:
        out.append(_feedback(coach))
    out.append(foot(link("Reset", "reset"), link("Skip", "skip"), link("Home", "home")))
    return "".join(out)


def _runner_title(coach):
    r = coach.runner
    kind = r["kind"]
    n, i = len(r["items"]), r["index"] + 1
    if kind == "warmup":
        return "Warm-up from earlier chapters, %d of %d" % (i, n)
    if kind == "quiz":
        return "%s quiz, question %d of %d" % (coach.chapter.title, i, n)
    if kind == "review":
        return "Review, question %d of %d" % (i, n)
    return "Practice, question %d" % i


def _runner_bar(coach):
    r = coach.runner
    states = []
    for i in range(len(r["items"])):
        if i < len(r["results"]):
            states.append("right" if r["results"][i][1] else "wrong")
        else:
            states.append("now" if i == r["index"] else "")
    return segments(states)


def _streak(coach):
    n = coach.runner["streak"]
    return ' <span class="streak">%d in a row.</span>' % n if n >= 3 else ""


def _runner(coach):
    q = coach.question
    platform = _platform(coach)
    out = ['<p class="crumb">%s</p>' % esc(_runner_title(coach)), _runner_bar(coach)]
    answered = coach.answered
    if q.format == "do":
        out.append("<h1>Show me</h1>")
        out.append('<p class="task">%s</p>' % esc(q.prompt))
        if coach.hinted or answered:
            out.append(caps_html(coach.shortcuts.caps(q.skill), "mid"))
        if not answered:
            out.append('<p class="muted">The outlined text is in the practice file. Use the '
                       'shortcut, no menus. %s</p>' % link("Show the keys", "hint"))
            out.append(_feedback(coach))
        else:
            sk, _ = course.skill(q.skill)
            if answered["correct"]:
                out.append('<div class="note good">%s%s</div>' % (
                    _done_line(dict(coach.feedback or {}, praise="Right."), sk.done),
                    _streak(coach)))
            else:
                out.append('<div class="note warn"><span class="head">Done, with the keys shown.'
                           '</span> It comes back soon, so you can try it from memory.</div>')
    else:
        out.append("<h1>%s</h1>" % esc(q.prompt))
        if q.format == "action":
            out.append(caps_html(coach.shortcuts.caps(q.skill), "hero"))
        if q.format == "predict":
            out.append(caps_html(coach.shortcuts.caps(q.skill), "mid"))
            out.append('<p class="muted small">The text before is in the practice file.</p>')
        grid = q.format == "predict"
        out.append('<div class="%s">' % ("grid" if grid else "list"))
        for i, choice in enumerate(q.choices):
            cls = ""
            if answered:
                if i == q.correct:
                    cls = "right"
                elif i == answered["chosen"]:
                    cls = "wrong"
                else:
                    cls = "dim"
            if "caps" in choice:
                body = inline_caps(choice["caps"])
            elif "lines" in choice:
                body = code_block(choice["lines"])
            else:
                body = esc(choice["text"])
            label = '<span class="num">%d&nbsp;&nbsp;</span>' % (i + 1)
            inner = label + body if answered else link(label + body, "answer", i)
            out.append('<div class="choice %s">%s</div>' % (cls, inner))
        out.append("</div>")
        if not answered:
            out.append('<p class="muted small">Press 1 to 4, or click an answer.</p>')
        else:
            if answered["correct"]:
                out.append('<div class="note good"><span class="head">Right.</span> %s%s</div>'
                           % (esc(q.explain), _streak(coach)))
            else:
                out.append('<div class="note bad"><span class="head">Not this time.</span> %s'
                           ' It comes back soon.</div>' % esc(q.explain))
    if answered:
        out.append('<div class="go">%s <span class="muted small">or press %s</span></div>' % (
            link("Next", "next"), enter_cap(platform)))
    out.append(foot(link("Skip", "skip"), link("Home", "home")))
    return "".join(out)


def _challenge(coach):
    ch = coach.challenge
    platform = _platform(coach)
    out = ['<p class="crumb">%s, challenge</p>' % esc(coach.chapter.title),
           "<h1>Tidy this up</h1>",
           '<p class="lead">Make the practice file look like this, using the shortcuts from this '
           'chapter.</p>',
           code_block(ch["target"].lines)]
    out.append("<h2>What needs doing</h2>")
    out.extend('<p class="muted">%s</p>' % esc(t) for t in ch["tasks"])
    if coach.challenge_done:
        par = ch["par"]
        verdict = ("right on par" if coach.used == par else
                   "under par" if coach.used < par else "par is %d" % par)
        out.append('<div class="note good"><span class="head">Tidy.</span> %d shortcuts, %s.'
                   '</div>' % (coach.used, verdict))
        out.append('<div class="go">%s <span class="muted small">or press %s</span></div>' % (
            link("See how you did", "next"), enter_cap(platform)))
    else:
        out.append('<p class="muted small" style="margin-top: 1rem;">Shortcuts used: %d. Par is '
                   '%d.</p>' % (coach.used, ch["par"]))
    out.append(foot(link("Reset", "reset"), link("Skip", "skip"), link("Home", "home")))
    return "".join(out)


def _summary(coach):
    ch = coach.chapter
    p = coach.progress
    platform = _platform(coach)
    record = p["chapters"].get(ch.id, {})
    out = ['<p class="crumb">Chapter %d done</p>' % ch.number,
           '<div class="big">%d of %d</div>' % (record.get("right", 0), record.get("asked", 0)),
           '<p class="lead muted">quiz questions right</p>',
           "<h2>Your shortcuts</h2>"]
    for s in ch.skills:
        out.append('<div class="skill"><span class="name">%s</span>%s &nbsp;%s</div>' % (
            esc(s.title), meter(leitner.strength(p, s.id, questions.FORMATS)),
            inline_caps(coach.shortcuts.caps(s.id))))
    soon = len(leitner.due(p, p["chapters_done"], coach.day + 1))
    out.append("<h2>What happens next</h2>")
    out.append("<p>%d question%s come%s back tomorrow, the ones you're least sure of first. Each "
               "time you get one right, it waits longer before it comes back.</p>" % (
                   soon, "" if soon == 1 else "s", "s" if soon == 1 else ""))
    out.append('<p>Now take a five-minute break. Stepping away lets the new shortcuts settle; '
               'they stick better than if you rush on.</p>')
    out.append('<div class="go">%s <span class="muted small">or press %s</span></div>' % (
        link("Home", "next"), enter_cap(platform)))
    return "".join(out)


def _message(title, text, go="Home"):
    def draw(coach):
        return ('<h1>%s</h1><p class="lead">%s</p><div class="go">%s <span class="muted small">'
                'or press %s</span></div>' % (esc(title), esc(text), link(go, "next"),
                                              enter_cap(_platform(coach))))
    return draw


PLACEHOLDER_CSS = """
body { margin: 0; padding: 0; font-family: system; color: var(--foreground); }
.box { padding: 3.2rem 2.2rem; }
.say { font-size: 1.25rem; color: color(var(--foreground) alpha(0.6)); }
.cap { font-family: system; font-weight: bold; font-size: 1.05rem; padding: 0.25rem 0.6rem;
       border-radius: 0.4rem; color: var(--foreground);
       background-color: color(var(--background) blend(var(--foreground) 84%));
       border-bottom: 0.18rem solid color(var(--background) blend(var(--foreground) 62%)); }
"""


def _cap(text):
    return '<span class="cap">%s</span>' % esc(text)


def placeholder(coach, phase):
    """What the empty practice file says, so the left side always helps."""
    enter = _cap(ENTER[_platform(coach)])
    if phase == "answer":
        text = "Answer in the coach: press %s %s %s or %s" % (_cap("1"), _cap("2"), _cap("3"),
                                                              _cap("4"))
    elif coach.screen == "home":
        resume = coach._resume_point()
        text = "Press %s to %s" % (enter, "carry on where you left off" if resume else
                                   "start chapter 1")
    elif phase == "next":
        text = "Press %s to go on" % enter
    else:
        text = "The coach is on the right."
    return ('<body id="sublime-tutor-message"><style>%s</style><div class="box">'
            '<span class="say">%s</span></div></body>' % (PLACEHOLDER_CSS, text))


SCREENS = {
    "home": _home,
    "intro": _intro,
    "step": _step,
    "warmup": _runner,
    "quiz": _runner,
    "review": _runner,
    "practice": _runner,
    "challenge": _challenge,
    "summary": _summary,
    "review_done": _message("Review done", "Everything due is reviewed. The ones you missed come "
                            "back first next time."),
    "nothing_due": _message("Nothing to review", "You're all caught up. Practice instead, or "
                            "come back tomorrow."),
    "nothing_learnt": _message("Nothing to practise yet", "Finish a chapter first, then practise "
                               "its shortcuts here."),
}
