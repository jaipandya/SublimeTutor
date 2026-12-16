# coding: utf-8
"""Sublime Tutor: learn Sublime Text by pressing the keys.

The commands and event listeners that Sublime Text loads. They stay thin:
the coach lives in tutor/, and tutor/driver.py connects it to the editor.
"""
import sys

# Sublime Text reloads this file when the package changes, but not the modules
# it imports. Forget them, so a reload picks up every change.
_PREFIX = __package__ + ".tutor"
for _name in [n for n in sys.modules if n == _PREFIX or n.startswith(_PREFIX + ".")]:
    del sys.modules[_name]

import sublime  # noqa: E402
import sublime_plugin  # noqa: E402

from .tutor import driver  # noqa: E402

# Sublime Tutor 3 is written and tested for this build and later. Package
# Control serves 2.x to older builds; this covers a git install or an early
# tag, so an older build gets a message instead of a coach that may break.
MIN_BUILD = 4213


def supported():
    return int(sublime.version()) >= MIN_BUILD


def explain_old_build():
    sublime.message_dialog(
        "Sublime Tutor 3 needs Sublime Text 4, build {} or later. This is "
        "build {}.\n\nPlease update Sublime Text from "
        "https://www.sublimetext.com/download, then start Sublime Tutor "
        "again.".format(MIN_BUILD, sublime.version()))


def plugin_loaded():
    if supported():
        driver.adopt()


def plugin_unloaded():
    driver.shutdown()


class SublimeTutorCommand(sublime_plugin.WindowCommand):
    """Open the tutor, or bring its window to the front."""

    def run(self):
        if not supported():
            explain_old_build()
            return
        driver.start()


class SublimeTutorActionCommand(sublime_plugin.WindowCommand):
    """A coach action: next, hint, reset, skip, home, answer, review, practice."""

    def run(self, name, arg=None):
        if not supported():
            explain_old_build()
            return
        session = driver.session_for(self.window)
        if session:
            session.action(name, arg)
        elif name in ("review", "practice"):
            driver.start().action(name, arg)

    def is_enabled(self, name=None, arg=None):
        if not supported():
            return False
        return name in ("review", "practice") or driver.session_for(self.window) is not None


class SublimeTutorReplaceCommand(sublime_plugin.TextCommand):
    """Put an exercise's text in the practice file, with the cursor placed."""

    def run(self, edit, text, sels=None, row=0, col=0):
        view = self.view
        view.replace(edit, sublime.Region(0, view.size()), text)
        view.sel().clear()
        for (ar, ac), (cr, cc) in sels or [[[row, col], [row, col]]]:
            view.sel().add(sublime.Region(view.text_point(ar, ac), view.text_point(cr, cc)))
        view.show(view.sel()[-1].b)


class SublimeTutorNoopCommand(sublime_plugin.TextCommand):
    """The command of the key observers. It never runs: see tools/keymaps.py."""

    def run(self, edit):
        pass


class SublimeTutorListener(sublime_plugin.EventListener):

    def on_query_context(self, view, key, operator, operand, match_all):
        if not key.startswith("sublime_tutor."):
            return None
        session = driver.session_for_view(view)
        if key == "sublime_tutor.pressed":
            # Note the key press, then answer no, so Sublime Text runs the
            # shortcut's own binding as usual
            if session and view == session.practice:
                session.pressed(operand)
            return False
        if key == "sublime_tutor.phase":
            matches = bool(session) and view == session.practice and session.phase == operand
            return matches if operator == sublime.OP_EQUAL else not matches
        return None

    def on_text_command(self, view, name, args):
        # When a command starts: Paste from history waits in its list until
        # the learner picks, and only then reports that it ran
        if view.settings().get("sublime_tutor_practice"):
            session = driver.session_for_view(view)
            if session and view == session.practice:
                session.command_starting(name)
        return None

    def on_post_text_command(self, view, name, args):
        if not view.settings().get("sublime_tutor_practice"):
            return
        session = driver.session_for_view(view)
        if session and view == session.practice:
            session.command_ran(name, args)

    def on_post_window_command(self, window, name, args):
        if not window.settings().get("sublime_tutor_window"):
            return
        session = driver.session_for(window)
        if session:
            session.command_ran(name, args, window_command=True)

    def on_activated(self, view):
        # Opening the command palette or Goto Anything runs no command that
        # plugins hear about, but its input field becomes active
        session = driver.session_for(view.window() or sublime.active_window())
        if not session:
            return
        element = view.element()
        if element in driver.OVERLAY_INPUTS:
            session.overlay_opened(element, view)
        elif element == "replace:input:replace":
            session.replace_field(view)
        elif element is None:
            # A file has the keyboard again: the overlay is closed
            session.overlay_open = False

    def on_selection_modified(self, view):
        # Goto Line and jumps move the cursor without running a text command
        if not view.settings().get("sublime_tutor_practice"):
            return
        session = driver.session_for_view(view)
        if session and view == session.practice:
            session.modified()

    def on_modified(self, view):
        if not view.settings().get("sublime_tutor_practice"):
            return
        session = driver.session_for_view(view)
        if session and view == session.practice:
            session.modified()

    def on_pre_close(self, view):
        window = view.window()
        if window and window.settings().get("sublime_tutor_window"):
            session = driver.session_for(window)
            if session:
                session.view_closed(view)

    def on_pre_close_window(self, window):
        driver.forget(window.id())
