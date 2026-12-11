# coding: utf-8
"""Sublime Tutor: an interactive tutorial for Sublime Text.

Defines the sublime_tutor command, used by the Help menu, the command palette
and the example key binding in Example.sublime-keymap. It opens the tutorial
for the current platform as a project in a new window.
"""
import os
import subprocess

import sublime
import sublime_plugin

PACKAGE_DIR = os.path.dirname(os.path.realpath(__file__))

# Tutorial folder for each value of sublime.platform()
TUTORIAL_DIRS = {"osx": "macos", "windows": "windows", "linux": "linux"}


def tutorial_dir(platform):
    """Folder with the lessons for the given platform."""
    return os.path.join(PACKAGE_DIR, "tutorial", TUTORIAL_DIRS.get(platform, "linux"))


def command_line(executable, platform):
    """The program that opens files and projects in Sublime Text.

    On macOS sublime.executable_path() is the app's internal binary, so use
    the subl helper that ships inside the app bundle instead.
    """
    if platform == "osx" and ".app/" in executable:
        app = executable[:executable.rfind(".app/") + 5]
        return app + "Contents/SharedSupport/bin/subl"
    return executable


class SublimeTutorCommand(sublime_plugin.WindowCommand):
    """Open Sublime Tutor in a new window."""

    def run(self):
        platform = sublime.platform()
        folder = tutorial_dir(platform)
        project = os.path.join(folder, "sublimetutor.sublime-project")
        readme = os.path.join(folder, "README.md")
        if not os.path.isfile(project):
            sublime.error_message(
                "Sublime Tutor could not find its lessons in:\n\n%s\n\n"
                "Please reinstall the Sublime Tutor package." % folder)
            return
        program = command_line(sublime.executable_path(), platform)
        # CREATE_NO_WINDOW keeps a console window from flashing up on Windows
        subprocess.Popen(
            [program, "--project", project, readme], cwd=folder,
            creationflags=subprocess.CREATE_NO_WINDOW if platform == "windows" else 0)
