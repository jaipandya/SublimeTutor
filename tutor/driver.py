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

import sublime

from . import edits, render, store
from .flow import Coach
from .keys import Shortcuts

PACKAGE = __package__.split(".")[0]
SETTINGS = "Sublime Tutor.sublime-settings"
TABLE_RESOURCE = "Packages/%s/source/shortcuts.json" % PACKAGE
MARKS = "sublime_tutor_marks"
PRESS_WINDOW = 1.0   # seconds between a key press and its command
KEYBOARD_CHECK_MS = 250
EXERCISE_DEFAULTS = {"rulers": [], "wrap_width": 0}

PLAIN = "Packages/Text/Plain text.tmLanguage"

SESSIONS = {}        # window id -> Session
_SYNTAXES = []


def available_syntaxes():
    if not _SYNTAXES:
        _SYNTAXES.append({s.path for s in sublime.list_syntaxes()})
    return _SYNTAXES[0]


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
        self.loading = False
        self.check_pending = False
        self.token = 0
        self.errors = []
        # A plugin reload leaves the old session's message behind
        practice.erase_phantoms("sublime_tutor_message")
        self.phantoms = sublime.PhantomSet(practice, "sublime_tutor_message")
        self.coach = Coach(load_progress(), Shortcuts(shortcut_table(), sublime.platform()),
                           today())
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

    def _effect_later(self, effect):
        token = self.token

        def run():
            if self.token == token and self.alive():
                self.coach.action(effect["action"])
                self.flush()
        sublime.set_timeout(run, effect["ms"])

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
        # and keys like Enter and 1 to 4, all happen there
        self.window.focus_view(self.practice)

    def restore(self):
        """Bring back a practice file or coach that was closed."""
        if not self.window.is_valid():
            return
        if not self.practice.is_valid():
            self.practice = make_practice(self.window)
            self.phantoms = sublime.PhantomSet(self.practice, "sublime_tutor_message")
            if getattr(self, "last_load", None):
                self._effect_load(self.last_load)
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
        if not self.window.is_valid():
            return
        self.restore()
        sheet = self.window.active_sheet()
        if sheet and self.sheet and sheet.id() == self.sheet.id():
            self.window.focus_view(self.practice)
        sublime.set_timeout(self.keep_keyboard, KEYBOARD_CHECK_MS)

    def pressed(self, skill_id):
        self.presses.append((skill_id, time.time()))

    def command_ran(self, name, args):
        if self.loading or name.startswith("sublime_tutor"):
            return
        now = time.time()
        keyed = False
        for skill_id, at in self.presses:
            if now - at <= PRESS_WINDOW and self.coach.shortcuts.matches(skill_id, name, args):
                keyed = True
        self.presses = [(s, t) for s, t in self.presses if now - t <= PRESS_WINDOW]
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
                self.coach.changed(self.buffer(), list(self.commands))
                self.flush()
        sublime.set_timeout(check, 20)

    def buffer(self):
        view = self.practice
        text = view.substr(sublime.Region(0, view.size()))
        sel = view.sel()
        row, col = view.rowcol(sel[0].b) if len(sel) else (0, 0)
        return edits.Buffer.from_text(text, row, col)

    def alive(self):
        return self.window.is_valid() and self.practice.is_valid()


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
            window.focus_view(session.practice)
            return session
    sublime.run_command("new_window")
    window = sublime.active_window()
    settings = sublime.load_settings(SETTINGS)
    width = min(max(float(settings.get("coach_width", 0.42)), 0.3), 0.6)
    window.set_layout({"cols": [0.0, 1.0 - width, 1.0], "rows": [0.0, 1.0],
                       "cells": [[0, 0, 1, 1], [1, 0, 2, 1]]})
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
        sheet = next((s for s in window.sheets()
                      if isinstance(s, sublime.HtmlSheet) and s.id() == sheet_id), None)
        if practice and sheet:
            SESSIONS[window.id()] = Session(window, practice, sheet)


def forget(window_id):
    SESSIONS.pop(window_id, None)
