"""Sublime Tutor's window: the practice file, the coach, and what joins them.

The only module besides sublime_tutor.py that talks to Sublime Text. It
opens the tutor window, carries out the coach's effects (load text, mark
lines, save progress), and passes what the learner does back to the coach.
"""
import datetime
import json
import os
import time
import traceback
import urllib.parse
import webbrowser

import sublime

from . import drills, edits, render, store
from .flow import Coach
from .keys import Shortcuts

PACKAGE = __package__.split(".")[0]
SETTINGS = "Sublime Tutor.sublime-settings"
TABLE_RESOURCE = "Packages/%s/source/shortcuts.json" % PACKAGE
MARKS = "sublime_tutor_marks"
ISSUES = "https://github.com/jaipandya/SublimeTutor/issues/new"
PRESS_WINDOW = 1.0   # seconds between a key press and its command
KEYBOARD_CHECK_MS = 250
AFTER_PASS_MS = 1200  # how long a panel stays open after an exercise passes
# Input fields of overlays, and the command that opened them
OVERLAY_INPUTS = {"command_palette:input": "command_palette", "goto_anything:input": "goto"}
# The tutor window: the practice file on the left, the coach on the right
LAYOUT = {"cols": [0.0, 0.58, 1.0], "rows": [0.0, 1.0], "cells": [[0, 0, 1, 1], [1, 0, 2, 1]]}
EXERCISE_DEFAULTS = {"rulers": [], "wrap_width": 0, "spell_check": False, "mini_diff": False}

PLAIN = "Packages/Text/Plain text.tmLanguage"

SESSIONS = {}        # window id -> Session
_SYNTAXES = []


def available_syntaxes():
    if not _SYNTAXES:
        _SYNTAXES.append({s.path for s in sublime.list_syntaxes()})
    return _SYNTAXES[0]


def project_path():
    """The small practice project the Goto chapter jumps around in."""
    return os.path.join(sublime.cache_path(), "Sublime Tutor", "project")


def write_project():
    folder = project_path()
    try:
        os.makedirs(folder, exist_ok=True)
        for name, text in drills.PROJECT.items():
            path = os.path.join(folder, name)
            current = None
            if os.path.exists(path):
                with open(path, encoding="utf-8") as handle:
                    current = handle.read()
            if current != text:
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(text)
    except OSError as error:
        print("Sublime Tutor: could not write the practice project: %s" % error)
    return folder


def progress_path():
    return os.path.join(sublime.packages_path(), "User", "Sublime Tutor", "progress.json")


def load_progress():
    path = progress_path()
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except OSError:
        return store.fresh()
    progress, ok = store.loads(text)
    if not ok:
        # Keep the damaged file for whoever wants to look at it
        try:
            os.replace(path, path + ".damaged")
        except OSError:
            pass
    return progress


def save_progress(progress):
    text = store.dumps(progress)
    path = progress_path()

    def write():
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path + ".tmp", "w", encoding="utf-8") as handle:
                handle.write(text)
            os.replace(path + ".tmp", path)
        except OSError as error:
            print("Sublime Tutor: could not save progress: %s" % error)
    sublime.set_timeout_async(write, 0)


def today():
    return datetime.date.today().toordinal()


def forgiving():
    """The forgiving setting: on for Windows unless the learner says otherwise."""
    value = sublime.load_settings(SETTINGS).get("forgiving")
    return sublime.platform() == "windows" if value is None else bool(value)


def package_version():
    """The newest version in messages.json."""
    try:
        versions = json.loads(sublime.load_resource("Packages/%s/messages.json" % PACKAGE))
        return max((v for v in versions if v[0].isdigit()),
                   key=lambda v: tuple(int(p) for p in v.split(".")))
    except Exception:
        return "unknown"


def shortcut_table():
    return json.loads(sublime.load_resource(TABLE_RESOURCE))


class Session:
    """One tutor window."""

    def __init__(self, window, practice, sheet):
        self.window = window
        self.practice = practice
        self.sheet = sheet
        self.phase = "home"
        self.commands = []
        self.presses = []
        self.starting = {}  # command name -> when it started
        self.loading = False
        self.check_pending = False
        self.token = 0
        self.errors = []
        self.staged = False
        # The window's current session. After a plugin reload the old session's
        # timers still run, from the old code: they see they're no longer the
        # owner and stop, instead of drawing their old screen over the new one
        self.owner = "%d.%f" % (id(self), time.time())
        window.settings().set("sublime_tutor_owner", self.owner)
        # A plugin reload leaves the old session's message behind
        practice.erase_phantoms("sublime_tutor_message")
        self.phantoms = sublime.PhantomSet(practice, "sublime_tutor_message")
        self.project = write_project()
        if not window.project_data():
            window.set_project_data({"folders": [{"path": self.project,
                                                  "name": "Practice project"}]})
        self.coach = Coach(load_progress(), Shortcuts(shortcut_table(), sublime.platform()),
                           today(), forgiving=forgiving())
        self.flush()
        sublime.set_timeout(self.keep_keyboard, KEYBOARD_CHECK_MS)

    # ----- coach -> Sublime Text -------------------------------------------

    def flush(self):
        """Carry out the coach's effects, then redraw it.

        Each effect runs on its own: if one fails, the rest still happen and
        the coach is still redrawn, so the screen never falls out of step.
        """
        for effect in self.coach.take_effects():
            try:
                getattr(self, "_effect_" + effect["do"])(effect)
            except Exception:
                self.failed("effect %s" % effect["do"])
        try:
            self.draw()
        except Exception:
            self.failed("draw")

    def failed(self, what):
        message = traceback.format_exc()
        self.errors.append("%s: %s" % (what, message))
        print("Sublime Tutor: %s failed\n%s" % (what, message))

    def draw(self):
        if self.sheet:
            self.sheet.set_contents(render.render(self.coach))
        self._placeholder()

    def _effect_load(self, effect):
        self.last_load = effect
        self._unstage()
        # A panel or overlay from the last exercise would take the keys
        if self.window.active_panel():
            self.window.run_command("hide_panel")
        self.window.run_command("hide_overlay")
        self.overlay_open = False
        view = self.practice
        buffer = effect["buffer"]
        self.loading = True
        self.token += 1
        view.set_read_only(False)
        view.run_command("sublime_tutor_replace", {
            "text": buffer.text() if buffer.lines != [""] else "",
            "sels": [list(map(list, s)) for s in buffer.sels]})
        # Settings an exercise needs, such as a ruler, last only for that exercise
        settings = dict(EXERCISE_DEFAULTS)
        settings.update(effect.get("settings") or {})
        for key, value in settings.items():
            view.settings().set(key, value)
        if hasattr(view, "clear_undo_stack"):
            # Undo shouldn't bring back the previous exercise
            view.clear_undo_stack()
        self._file(effect.get("file"), effect.get("syntax"))
        view.set_read_only(not effect["editable"])
        # Nothing to edit: no line numbers or current line, just the message
        for key in ("highlight_line", "line_numbers", "gutter"):
            view.settings().set(key, bool(effect["editable"]))
        self._marks(effect["marks"], effect["note"], good=False)
        self.commands = []
        self.presses = []
        self.loading = False
        if effect["editable"]:
            self.window.focus_view(view)
        if effect.get("stage"):
            self._stage(effect["stage"])
        # Once the tabs have settled (switching tabs counts as a jump), start
        # the jump history at the exercise's cursor
        token = self.token
        sublime.set_timeout(lambda: self.token == token and self.alive() and
                            start_jumps(self.window, self.practice), 150)

    def _file(self, name, syntax):
        """Name the practice tab after the exercise's file, with its colours."""
        view = self.practice
        view.set_name(name or "Practice")
        syntax = syntax or PLAIN
        if syntax not in available_syntaxes():
            syntax = PLAIN
        if view.settings().get("syntax") != syntax:
            view.assign_syntax(syntax)

    def _effect_mark(self, effect):
        self._marks(effect["rows"], effect["note"], good=effect["good"])
        if effect["good"]:
            # Done. An exercise often passes while the learner is still typing:
            # the Find panel selects the match before Return. Their next keys
            # mustn't change the file, so it is read-only until the next
            # exercise loads, and the panel closes a moment later, not under
            # their fingers. The next load puts the window back.
            self.practice.set_read_only(True)
            if self.staged:
                # A window exercise ends on a key press, not typing: put the
                # window back now, so Return reaches the coach
                self._unstage()
                self.window.focus_view(self.practice)
            token = self.token

            def tidy():
                if self.token == token and self.alive():
                    if self.window.active_panel():
                        self.window.run_command("hide_panel")
                    self.window.run_command("hide_overlay")
                    self.window.focus_view(self.practice)
            sublime.set_timeout(tidy, AFTER_PASS_MS)

    # ----- window exercises: a stage of tabs and columns, and putting it back

    def _stage(self, stage):
        """Set the window up for a Panes and tabs exercise."""
        window = self.window
        self.closed, self.most_selected = set(), 1
        if stage.get("groups") == 3:
            window.set_layout({"cols": [0.0, 0.29, 0.58, 1.0], "rows": [0.0, 1.0],
                               "cells": [[0, 0, 1, 1], [1, 0, 2, 1], [2, 0, 3, 1]]})
            window.set_sheet_index(self.sheet, 2, 0)
        practice = self.practice
        blocks = stage.get("blocks") or []
        folds = blocks if stage.get("fold") == "all" else \
            [stage["block"]] if stage.get("fold") == "block" else []
        for first, last in folds:
            start = practice.line(practice.text_point(first, 0)).b
            end = practice.line(practice.text_point(last, 0)).b
            practice.fold(sublime.Region(start, end))
        if stage.get("reference"):
            # A saved version to compare with, so Sublime Text marks the changes
            practice.settings().set("mini_diff", True)
            practice.set_reference_document(stage["reference"])
        if stage.get("copied"):
            try:
                from Default.paste_from_history import g_clipboard_history
                for text in stage["copied"]:
                    g_clipboard_history.push_text(text)
            except ImportError:
                pass
        tabs = stage.get("tabs") or []
        for i, name in enumerate(tabs):
            group = 1 if stage.get("split") and i > 0 else 0
            view = window.open_file(os.path.join(self.project, name))
            window.set_view_index(view, group, len(window.views_in_group(group)))
        active = stage.get("active")
        for view in window.views():
            if active and os.path.basename(view.file_name() or "") == active:
                window.focus_view(view)
        self.staged = True

    def _unstage(self):
        """Put the window back: two columns, the coach on the right, no extra tabs."""
        if not getattr(self, "staged", False):
            return
        window = self.window
        self.practice.unfold(sublime.Region(0, self.practice.size()))
        if window.active_panel():
            window.run_command("hide_panel")
        for view in window.views():
            name = view.file_name() or ""
            if view.settings().get("sublime_tutor_practice"):
                continue
            if name.startswith(self.project) or (not name and view != self.practice):
                view.set_scratch(True)
                view.close()
        if window.num_groups() != 2 or window.get_sheet_index(self.sheet)[0] != 1:
            window.set_layout(LAYOUT)
            window.set_view_index(self.practice, 0, 0)
            window.set_sheet_index(self.sheet, 1, 0)
        if window.is_sidebar_visible():
            window.set_sidebar_visible(False)
        window.focus_view(self.practice)
        self.staged = False

    def view_closed(self, view):
        if getattr(self, "staged", False):
            self.closed.add(os.path.basename(view.file_name() or view.name()))

    def _effect_later(self, effect):
        token = self.token
        waited = [effect["ms"]]

        def run():
            if not (self.token == token and self.alive()):
                return
            if self.window.active_panel() and waited[0] < AFTER_PASS_MS + 300:
                # The learner is still in a panel: the Find panel passes the
                # exercise as it selects the match, before their Return and
                # Escape. Move on once it closes, or once it has been tidied
                # away, so those keys don't land in the next exercise
                waited[0] += 100
                sublime.set_timeout(run, 100)
                return
            self.coach.action(effect["action"])
            self.flush()
        sublime.set_timeout(run, effect["ms"])

    def _effect_report(self, effect):
        """Open a new GitHub issue, filled in with what the learner was doing.

        Nothing is sent: the browser shows the issue, and the learner decides.
        """
        lines = ["What happened:", "", "", "What I expected:", "", "", "---",
                 "Sublime Tutor %s, Sublime Text %s, %s" % (
                     package_version(), sublime.version(), sublime.platform())]
        if effect.get("chapter"):
            lines.append("Chapter: %s, screen: %s" % (effect["chapter"], effect["screen"]))
        if effect.get("skill"):
            lines.append("Shortcut: %s (%s)" % (effect["skill"], effect.get("keys") or ""))
        title = "Problem with %s" % effect["skill"] if effect.get("skill") else "Problem"
        webbrowser.open(ISSUES + "?" + urllib.parse.urlencode(
            {"title": title, "body": "\n".join(lines)}))

    def _effect_phase(self, effect):
        self.phase = effect["value"]
        self.practice.settings().set("sublime_tutor_phase", self.phase)

    def _effect_save(self, effect):
        save_progress(self.coach.progress)

    def _marks(self, rows, note, good):
        view = self.practice
        regions = [view.line(view.text_point(r, 0)) for r in rows
                   if 0 <= r < view.rowcol(view.size())[0] + 1]
        if not regions:
            view.erase_regions(MARKS)
            return
        scope = "region.greenish" if good else "region.orangish"
        colour = view.style_for_scope(scope).get("foreground", "")
        text = ("\u2713 " + note) if good else ("\u2190 " + note if note else "")
        # One annotation per region: the note on the first, nothing on the rest
        annotations = ['<span style="color: %s">%s</span>' % (colour, render.esc(text))] \
            + [""] * (len(regions) - 1) if text else []
        view.add_regions(MARKS, regions, scope, "", sublime.DRAW_NO_FILL,
                         annotations=annotations, annotation_color=colour)

    def _placeholder(self):
        """A message in the practice file when there's nothing to edit."""
        view = self.practice
        if view.size() == 0:
            html = render.placeholder(self.coach, self.phase)
            self.phantoms.update([sublime.Phantom(sublime.Region(0), html, sublime.LAYOUT_BLOCK)])
        else:
            self.phantoms.update([])

    # ----- Sublime Text -> coach -------------------------------------------

    def action(self, name, arg=None):
        self.coach.action(name, arg)
        self.flush()
        # Back to the practice file after a click in the coach: exercises,
        # and keys like Enter and 1 to 4, all happen there. A window exercise
        # has put its own tab in front: leave it there
        if not getattr(self, "staged", False):
            self.window.focus_view(self.practice)

    def restore(self):
        """Bring back a practice file or coach that was closed."""
        if not self.window.is_valid():
            return
        if getattr(self, "restoring", False):
            # Making the new practice file fires events that ask for the
            # session, and so for a restore: one is enough
            return
        self.restoring = True
        try:
            self._restore()
        finally:
            self.restoring = False

    def _restore(self):
        if not self.practice.is_valid():
            self.practice = make_practice(self.window)
            self.phantoms = sublime.PhantomSet(self.practice, "sublime_tutor_message")
            if getattr(self, "last_load", None):
                load = dict(self.last_load)
                if self.phase != "doing":
                    # The exercise is done: bring the file back, not its tabs
                    load.pop("stage", None)
                self._effect_load(load)
            self._effect_phase({"value": self.phase})
            self.draw()
        if self.sheet is None or self.sheet.window() is None:
            self.sheet = self.window.new_html_sheet("Sublime Tutor", "", 0, 1)
            self.window.settings().set("sublime_tutor_sheet", self.sheet.id())
            self.draw()
            self.window.focus_view(self.practice)

    def keep_keyboard(self):
        """Keep the keyboard in the practice file.

        A click in the coach gives it the keyboard, and Sublime Text runs no key
        bindings for an HTML sheet, so Return and 1 to 4 would do nothing. It
        doesn't report that focus moved either, so this checks four times a
        second, while the tutor window is open, and hands the keyboard back.
        """
        if not self.current():
            return
        self.restore()
        sheet = self.window.active_sheet()
        if sheet and self.sheet and sheet.id() == self.sheet.id():
            self.window.focus_view(self.practice)
        elif self.phase != "doing" and not self.window.active_panel() and \
                not getattr(self, "overlay_open", False):
            # Waiting for Return or 1 to 4, which only the practice file
            # hears: another file in front (a new file opened after an
            # exercise passed, say) would take those keys
            active = self.window.active_view()
            if active is not None and active != self.practice:
                self.window.focus_view(self.practice)
        drill = getattr(self.coach, "drill", None)
        if drill is not None and drill.target and self.phase == "doing":
            # Goto exercises end in another file, which reports no edits here
            self.schedule_check()
        sublime.set_timeout(self.keep_keyboard, KEYBOARD_CHECK_MS)

    def replace_field(self, view):
        """The Replace panel's second field has the keyboard.

        It keeps the text from last time, and Tab puts the cursor after it, so
        typing the new name as the exercise says would add to the old one.
        In a replace exercise the old text is selected, and typing replaces it.
        """
        question = getattr(self.coach, "question", None)
        playing = (getattr(self.coach, "drill", None), getattr(question, "drill", None))
        if any(d is not None and d.skill == "replace_all" for d in playing) and view.size():
            view.sel().clear()
            view.sel().add(sublime.Region(0, view.size()))

    def overlay_opened(self, element, view):
        """Record the command that opened an overlay, once its text is in place.

        Goto Symbol and Goto Line are Goto Anything opened with @ or : typed in.
        """
        self.overlay_open = True

        def record():
            if OVERLAY_INPUTS[element] == "command_palette":
                args = {"overlay": "command_palette"}
            else:
                text = view.substr(sublime.Region(0, min(view.size(), 1)))
                args = {"overlay": "goto", "text": text} if text in "@:#" and text else \
                    {"overlay": "goto", "show_files": True}
            self.command_ran("show_overlay", args, window_command=True)
        sublime.set_timeout(record, 30)

    def pressed(self, skill_id):
        self.presses.append((skill_id, time.time()))

    def command_starting(self, name):
        self.starting[name] = time.time()

    def command_ran(self, name, args, window_command=False):
        if self.loading or name.startswith("sublime_tutor"):
            return
        now = time.time()
        # Measure from when the command started: one that waits for the
        # learner (Paste from history's list) reports long after its keys
        began = self.starting.pop(name, now)
        keyed = False
        for skill_id, at in self.presses:
            if 0 <= began - at <= PRESS_WINDOW and \
                    self.coach.shortcuts.matches(skill_id, name, args):
                keyed = True
        self.presses = [(s, t) for s, t in self.presses if began - t <= PRESS_WINDOW]
        if not keyed and window_command:
            # Keys pressed inside a panel never reach the practice file's
            # observers, so a window command's keys can't be seen: unknown
            keyed = None
        if not keyed and args and "event" in args:
            # A menu item ran it. On macOS a shortcut that is also a menu's key
            # equivalent goes to the menu before any key binding, so it may
            # have been the keys or a click: say neither
            keyed = None
        self.commands.append({"command": name, "args": args or {}, "keyed": keyed})
        self.schedule_check()

    def modified(self):
        if not self.loading:
            self.schedule_check()

    def schedule_check(self):
        """Check once the command that changed the text has finished."""
        if self.check_pending:
            return
        self.check_pending = True

        def check():
            self.check_pending = False
            if self.alive():
                self.coach.changed(self.buffer(), list(self.commands), self.where())
                self.flush()
        sublime.set_timeout(check, 20)

    def where(self):
        """How the window looks: which file is in front and where the cursor is (Goto),
        and the tabs, columns and side bar (Panes and tabs)."""
        state = self._goto_state()
        window = self.window
        names = {}
        for view in window.views():
            name = os.path.basename(view.file_name() or "")
            if name:
                names[name] = window.get_view_index(view)[0]
        active = window.active_view()
        state.update({
            "folds": len(self.practice.folded_regions()),
            "min_folds": len(self.practice.folded_regions()),
            "panel": window.active_panel(),
            "spell_check": bool(self.practice.settings().get("spell_check")),
            "inline_diff": any(c["command"] == "toggle_inline_diff" for c in self.commands),
            "find_results": any(v.name() == "Find Results" for v in window.views()),
            "active": os.path.basename(active.file_name() or "") if active else None,
            "group": window.active_group(),
            "groups": window.num_groups(),
            "sidebar": window.is_sidebar_visible(),
            "untitled": any(not v.file_name() and v != self.practice and not v.is_scratch()
                            for v in window.views()),
        })
        selected = len(window.selected_sheets()) if hasattr(window, "selected_sheets") else 1
        self.most_selected = max(getattr(self, "most_selected", 1), selected)
        state["selected"] = selected
        state["multi_selected"] = self.most_selected > 1
        for name, group in names.items():
            state["open:" + name] = True
            state["group_of:" + name] = group
        for name in getattr(self, "closed", ()):
            state.setdefault("open:" + name, False)
            if name in names:
                state["reopened"] = True
        state.setdefault("reopened", False)
        return state

    def _goto_state(self):
        window = self.window
        view = window.active_view()
        if getattr(self, "overlay_open", False) or (
                view is not None and view == window.transient_view_in_group(
                    window.active_group())):
            # Goto Anything previews files and lines as you type: nothing has
            # been opened until Return
            return {"file": "", "row": -1}
        if view is None or view == self.practice:
            sel = self.practice.sel()
            return {"file": None, "row": self.practice.rowcol(sel[0].b)[0] if len(sel) else 0}
        name = view.file_name() or ""
        sel = view.sel()
        return {"file": os.path.basename(name),
                "row": view.rowcol(sel[0].b)[0] if len(sel) else 0}

    def buffer(self):
        view = self.practice
        text = view.substr(sublime.Region(0, view.size()))
        sels = [(view.rowcol(r.a), view.rowcol(r.b)) for r in view.sel()]
        return edits.Buffer.from_text(text, sels=sels or None)

    def current(self):
        return self.window.is_valid() and \
            self.window.settings().get("sublime_tutor_owner") == self.owner

    def alive(self):
        return self.current() and self.practice.is_valid()


# ----- opening and finding the tutor window --------------------------------

def session_for(window):
    if window is None:
        return None
    session = SESSIONS.get(window.id())
    if session and session.window.is_valid():
        if not session.practice.is_valid():
            session.restore()
        return session
    SESSIONS.pop(window.id(), None)
    return None


def session_for_view(view):
    window = view.window()
    return session_for(window) if window else None


def make_practice(window):
    """The practice file: a scratch view in the left group."""
    practice = window.new_file()
    window.set_view_index(practice, 0, 0)
    practice.set_scratch(True)
    practice.set_name("Practice")
    practice.assign_syntax("Packages/Text/Plain text.tmLanguage")
    s = practice.settings()
    for key, value in {
        "sublime_tutor_practice": True,
        "sublime_tutor_phase": "home",
        "auto_complete": False,
        "spell_check": False,
        "word_wrap": False,
        "detect_indentation": False,
        "tab_size": 4,
        "translate_tabs_to_spaces": True,
        "rulers": [],
        "mini_diff": False,
        "show_definitions": False,
        "scroll_past_end": False,
        "highlight_line": True,
        "line_padding_top": 2,
        "line_padding_bottom": 2,
        "margin": 12,
    }.items():
        s.set(key, value)
    font_size = sublime.load_settings(SETTINGS).get("practice_font_size")
    if font_size:
        s.set("font_size", font_size)

    return practice


def start():
    for window in sublime.windows():
        session = session_for(window)
        if session:
            window.bring_to_front()
            if not getattr(session, "staged", False):
                window.focus_view(session.practice)
            return session
    sublime.run_command("new_window")
    window = sublime.active_window()
    settings = sublime.load_settings(SETTINGS)
    width = min(max(float(settings.get("coach_width", 0.42)), 0.3), 0.6)
    LAYOUT["cols"] = [0.0, 1.0 - width, 1.0]
    window.set_layout(LAYOUT)
    if hasattr(window, "set_sidebar_visible"):
        window.set_sidebar_visible(False)
    if hasattr(window, "set_minimap_visible"):
        window.set_minimap_visible(False)
    window.settings().set("sublime_tutor_window", True)

    practice = make_practice(window)

    sheet = window.new_html_sheet("Sublime Tutor", "", 0, 1)
    window.settings().set("sublime_tutor_sheet", sheet.id())
    session = Session(window, practice, sheet)
    SESSIONS[window.id()] = session
    window.focus_view(practice)
    return session


def adopt():
    """After a plugin reload, take over the tutor windows that are still open."""
    for window in sublime.windows():
        if not window.settings().get("sublime_tutor_window") or session_for(window):
            continue
        practice = next((v for v in window.views()
                         if v.settings().get("sublime_tutor_practice")), None)
        # The coach is the HTML sheet whose id the window remembers
        sheet_id = window.settings().get("sublime_tutor_sheet")
        coaches = [s for s in window.sheets() if isinstance(s, sublime.HtmlSheet)]
        sheet = next((s for s in coaches if s.id() == sheet_id), coaches[-1] if coaches else None)
        if practice:
            # The tutor window has one coach: close any copy, such as one left by
            # two reloads in a row
            for other in coaches:
                if other != sheet:
                    other.close()
            # After a restart Sublime Text brings back the practice file but not
            # the coach (HTML sheets aren't saved): make a new one
            if sheet is None:
                if window.num_groups() != 2:
                    window.set_layout(LAYOUT)
                    window.set_view_index(practice, 0, 0)
                sheet = window.new_html_sheet("Sublime Tutor", "", 0, 1)
                window.settings().set("sublime_tutor_sheet", sheet.id())
            session = SESSIONS[window.id()] = Session(window, practice, sheet)
            # A reload in the middle of a window exercise leaves its tabs and
            # columns behind: put the window back
            session.staged = True
            session.closed = set()
            try:
                session._unstage()
            except Exception:
                session.failed("unstage after reload")


def start_jumps(window, view):
    """Start the tutor window's jump history afresh, at the view's cursor.

    Each exercise stands alone: Jump back shouldn't go to where an earlier
    exercise left the cursor, or to a file it opened. Sublime Text keeps the
    history per window, in Default/history_list.py.
    """
    try:
        from Default import history_list
        history_list.jump_history_dict.pop(window.id(), None)
        # Record the place directly, not with the add_jump_record command: a
        # command between two presses of Select next occurrence stops it
        # matching whole words, so a fast learner would select part of a name
        history_list._history_for_window(window).push_selection(view)
    except Exception:  # an older or changed Default package: leave it be
        pass


def forget(window_id):
    SESSIONS.pop(window_id, None)


def shutdown():
    """The plugin is unloading (an upgrade, or the package was disabled).

    Stop every session: their timers check the window's owner, and stop. The
    tutor windows stay open; a reload adopts them again.
    """
    for session in list(SESSIONS.values()):
        if session.window.is_valid() and session.current():
            session.window.settings().erase("sublime_tutor_owner")
    SESSIONS.clear()
