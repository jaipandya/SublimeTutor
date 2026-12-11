"""Checks on the package files that Sublime Text and Package Control read."""
import ast
import importlib
import os
import re
import sys
import types
import unittest
from unittest import mock

from support import ROOT, read, repo_path, sublime_json, tutorial

def top_level_files(extension):
    return sorted(f for f in os.listdir(ROOT) if f.endswith(extension))


class ResourceFileTests(unittest.TestCase):

    def test_resource_files_parse(self):
        names = [f for f in os.listdir(ROOT)
                 if f.startswith(("Default", "Example", "Main")) or f == "messages.json"]
        for platform in tutorial.PLATFORMS:
            names.append(os.path.join("tutorial", tutorial.load_shortcuts()["vars"][platform]["tutor_dir"],
                                      "sublimetutor.sublime-project"))
        self.assertGreaterEqual(len(names), 7)
        for name in names:
            with self.subTest(file=name):
                sublime_json.load(repo_path(name))

    def test_no_global_key_bindings(self):
        # Package Control doesn't accept key bindings that apply everywhere,
        # so the package only ships an example keymap, which Sublime Text
        # never loads
        self.assertEqual(top_level_files(".sublime-keymap"), ["Example.sublime-keymap"])

    def test_example_key_bindings_can_be_opened(self):
        base_file = "${packages}/Sublime Tutor/Example.sublime-keymap"
        user_file = "${packages}/User/Default (${platform}).sublime-keymap"
        entries = []

        def walk(items):
            for item in items:
                if item.get("command") == "edit_settings":
                    entries.append(item)
                walk(item.get("children", []))
        walk(sublime_json.load(repo_path("Main.sublime-menu")))
        walk(sublime_json.load(repo_path("Default.sublime-commands")))
        self.assertEqual(len(entries), 2)
        for entry in entries:
            with self.subTest(caption=entry["caption"]):
                self.assertEqual(entry["args"]["base_file"], base_file)
                self.assertEqual(entry["args"]["user_file"], user_file)

    def test_commands_used_by_resources_are_defined(self):
        source = read(repo_path("sublime_tutor.py"))
        tree = ast.parse(source)
        classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
        defined = {re.sub(r"(?<!^)(?=[A-Z])", "_", c[:-len("Command")]).lower()
                   for c in classes if c.endswith("Command")}
        used = set()
        for name in top_level_files(".sublime-keymap") + top_level_files(".sublime-commands"):
            used |= {entry["command"] for entry in sublime_json.load(repo_path(name))}

        def walk(items):
            for item in items:
                if "command" in item:
                    used.add(item["command"])
                walk(item.get("children", []))
        walk(sublime_json.load(repo_path("Main.sublime-menu")))
        # edit_settings is built into Sublime Text
        self.assertEqual(used - {"edit_settings"}, defined)

    def test_messages(self):
        messages = sublime_json.load(repo_path("messages.json"))
        self.assertIn("install", messages)
        for version, path in messages.items():
            with self.subTest(version=version):
                self.assertTrue(os.path.isfile(repo_path(path)), path)
                if version != "install":
                    self.assertRegex(version, r"^\d+\.\d+\.\d+$")

    def test_python_version_file(self):
        # 3.8 selects the newest plugin host (3.14 in build 4213 and later)
        self.assertEqual(read(repo_path(".python-version")).strip(), "3.8")

    def test_only_the_plugin_is_a_top_level_python_file(self):
        # Sublime Text loads every top level .py file in a package as a plugin
        self.assertEqual(top_level_files(".py"), ["sublime_tutor.py"])

    def test_unpacked_install(self):
        # The lessons must be real files on disk, so the package is not zipped
        self.assertTrue(os.path.isfile(repo_path(".no-sublime-package")))

    def test_plugin_avoids_syntax_newer_than_python_3_3(self):
        # Sublime Text 3 and builds before 4205 may run the plugin on Python 3.3
        tree = ast.parse(read(repo_path("sublime_tutor.py")))
        newer = (ast.JoinedStr, ast.NamedExpr, ast.AsyncFunctionDef, ast.Await)
        for node in ast.walk(tree):
            with self.subTest(node=type(node).__name__):
                self.assertNotIsInstance(node, newer)
            if isinstance(node, ast.FunctionDef):
                self.assertIsNone(node.returns)
            if isinstance(node, ast.arg):
                self.assertIsNone(node.annotation)


class FakeSublime(types.ModuleType):
    def __init__(self, platform, executable):
        super().__init__("sublime")
        self._platform = platform
        self._executable = executable
        self.errors = []

    def platform(self):
        return self._platform

    def executable_path(self):
        return self._executable

    def error_message(self, message):
        self.errors.append(message)


class PluginTests(unittest.TestCase):

    def load_plugin(self, platform, executable):
        fake = FakeSublime(platform, executable)
        plugin_api = types.ModuleType("sublime_plugin")
        plugin_api.WindowCommand = type("WindowCommand", (), {"__init__": lambda self, window=None: None})
        with mock.patch.dict(sys.modules, {"sublime": fake, "sublime_plugin": plugin_api}):
            sys.modules.pop("sublime_tutor", None)
            sys.path.insert(0, ROOT)
            try:
                module = importlib.import_module("sublime_tutor")
            finally:
                sys.path.remove(ROOT)
        return module, fake

    # The value of subprocess.CREATE_NO_WINDOW, which only exists on Windows
    CREATE_NO_WINDOW = 0x08000000

    def run_command(self, platform, executable):
        module, fake = self.load_plugin(platform, executable)
        with mock.patch.object(module.subprocess, "Popen") as popen, \
                mock.patch.object(module.subprocess, "CREATE_NO_WINDOW",
                                  self.CREATE_NO_WINDOW, create=True), \
                mock.patch.object(module, "sublime", fake):
            module.SublimeTutorCommand().run()
        return popen, fake

    def test_opens_the_lessons_for_each_platform(self):
        cases = {
            "osx": ("/Applications/Sublime Text.app/Contents/MacOS/sublime_text",
                    "/Applications/Sublime Text.app/Contents/SharedSupport/bin/subl", "macos"),
            "windows": (r"C:\Program Files\Sublime Text\sublime_text.exe",
                        r"C:\Program Files\Sublime Text\sublime_text.exe", "windows"),
            "linux": ("/opt/sublime_text/sublime_text", "/opt/sublime_text/sublime_text", "linux"),
        }
        for platform, (executable, program, folder) in cases.items():
            with self.subTest(platform=platform):
                popen, fake = self.run_command(platform, executable)
                self.assertEqual(fake.errors, [])
                args = popen.call_args[0][0]
                self.assertEqual(args[0], program)
                self.assertEqual(args[1], "--project")
                expected = os.path.realpath(os.path.join(ROOT, "tutorial", folder))
                self.assertEqual(args[2], os.path.join(expected, "sublimetutor.sublime-project"))
                self.assertEqual(args[3], os.path.join(expected, "README.md"))
                self.assertTrue(os.path.isfile(args[2]))
                self.assertTrue(os.path.isfile(args[3]))
                # No console window may flash up on Windows
                flags = popen.call_args[1]["creationflags"]
                self.assertEqual(flags, self.CREATE_NO_WINDOW if platform == "windows" else 0)

    def test_reports_missing_lessons(self):
        module, fake = self.load_plugin("osx", "/x/Sublime Text.app/Contents/MacOS/sublime_text")
        with mock.patch.object(module, "PACKAGE_DIR", "/nonexistent"), \
                mock.patch.object(module.subprocess, "Popen") as popen, \
                mock.patch.object(module, "sublime", fake):
            module.SublimeTutorCommand().run()
        popen.assert_not_called()
        self.assertEqual(len(fake.errors), 1)

    def test_tutorial_folders_match_the_build(self):
        module, _ = self.load_plugin("osx", "")
        table = tutorial.load_shortcuts()
        for platform in tutorial.PLATFORMS:
            with self.subTest(platform=platform):
                self.assertEqual(module.TUTORIAL_DIRS[platform], table["vars"][platform]["tutor_dir"])


if __name__ == "__main__":
    unittest.main()
