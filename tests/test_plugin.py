"""sublime_tutor.py with stand-ins for Sublime Text's modules.

Sublime Tutor 3 needs build 4213 or later. Package Control serves 2.x to
older builds, but a git install or an early tag could still put 3.x on one:
there it must say so instead of starting a coach that may break.
"""
import importlib.util
import sys
import types
import unittest

from support import repo_path

PACKAGE = "SublimeTutorUnderTest"


class FakeView:

    def __init__(self, element=None):
        self._element = element
        self.element_asked = False

    def element(self):
        self.element_asked = True
        return self._element

    def window(self):
        return None

    def settings(self):
        return {}


def load_plugin(build):
    """Import sublime_tutor.py as Sublime Text would on the given build."""
    for name in [n for n in sys.modules if n == PACKAGE or n.startswith(PACKAGE + ".")]:
        del sys.modules[name]
    calls = types.SimpleNamespace(dialogs=[])
    sublime = types.ModuleType("sublime")
    sublime.version = lambda: str(build)
    sublime.platform = lambda: "osx"
    sublime.message_dialog = calls.dialogs.append
    sublime.active_window = lambda: None
    sublime.OP_EQUAL = 0
    sublime_plugin = types.ModuleType("sublime_plugin")
    for name in ("WindowCommand", "TextCommand", "EventListener"):
        setattr(sublime_plugin, name, type(name, (), {"__init__": lambda self, *a: None}))
    sys.modules["sublime"] = sublime
    sys.modules["sublime_plugin"] = sublime_plugin

    package = types.ModuleType(PACKAGE)
    package.__path__ = [repo_path()]
    sys.modules[PACKAGE] = package
    spec = importlib.util.spec_from_file_location(
        PACKAGE + ".sublime_tutor", repo_path("sublime_tutor.py"))
    plugin = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = plugin
    spec.loader.exec_module(plugin)
    return plugin, calls


class OldBuildTests(unittest.TestCase):

    def tearDown(self):
        for name in [n for n in sys.modules
                     if n in ("sublime", "sublime_plugin") or n.startswith(PACKAGE)]:
            del sys.modules[name]

    def test_the_minimum_build_is_4213(self):
        plugin, _ = load_plugin(4213)
        self.assertEqual(plugin.MIN_BUILD, 4213)
        self.assertTrue(plugin.supported())
        plugin, _ = load_plugin(4212)
        self.assertFalse(plugin.supported())

    def test_start_on_an_old_build_explains_and_starts_nothing(self):
        plugin, calls = load_plugin(4200)
        started = []
        plugin.driver.start = lambda: started.append(True)
        plugin.SublimeTutorCommand().run()
        self.assertEqual(started, [])
        self.assertEqual(len(calls.dialogs), 1)
        self.assertIn("4213", calls.dialogs[0])
        self.assertIn("4200", calls.dialogs[0])

    def test_review_and_practice_on_an_old_build_start_nothing(self):
        plugin, calls = load_plugin(4200)
        plugin.driver.start = lambda: self.fail("the coach started")
        plugin.driver.session_for = lambda window: None
        command = plugin.SublimeTutorActionCommand()
        command.window = None
        self.assertFalse(command.is_enabled("review"))
        command.run("review")
        self.assertEqual(len(calls.dialogs), 1)

    def test_an_old_build_resumes_no_tutor_window(self):
        plugin, _ = load_plugin(4200)
        plugin.driver.adopt = lambda: self.fail("a tutor window was resumed")
        plugin.plugin_loaded()

    def test_a_supported_build_starts_the_coach(self):
        plugin, calls = load_plugin(4215)
        started = []
        plugin.driver.start = lambda: started.append(True)
        plugin.SublimeTutorCommand().run()
        self.assertEqual(started, [True])
        self.assertEqual(calls.dialogs, [])

    def test_activating_a_view_outside_the_tutor_asks_no_new_api(self):
        # View.element() is newer than build 4000: ask it only in the tutor
        plugin, _ = load_plugin(4200)
        plugin.driver.session_for = lambda window: None
        view = FakeView()
        plugin.SublimeTutorListener().on_activated(view)
        self.assertFalse(view.element_asked)


if __name__ == "__main__":
    unittest.main()
