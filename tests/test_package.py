"""Checks on the package files that Sublime Text and Package Control read."""
import ast
import os
import re
import subprocess
import unittest

from support import ROOT, read, repo_path, sublime_json, tutorial
from tutor import course, keys

def top_level_files(extension):
    return sorted(f for f in os.listdir(ROOT) if f.endswith(extension))


class ResourceFileTests(unittest.TestCase):

    def test_resource_files_parse(self):
        names = [f for f in os.listdir(ROOT)
                 if f.startswith(("Default", "Example", "Main", "Sublime Tutor."))
                 or f == "messages.json"]
        for platform in tutorial.PLATFORMS:
            names.append(os.path.join("tutorial", tutorial.load_shortcuts()["vars"][platform]["tutor_dir"],
                                      "sublimetutor.sublime-project"))
        self.assertGreaterEqual(len(names), 7)
        for name in names:
            with self.subTest(file=name):
                sublime_json.load(repo_path(name))

    def keymaps(self):
        return {name: sublime_json.load(repo_path(name)) for name in top_level_files(".sublime-keymap")
                if name.startswith("Default")}

    def test_keymaps_exist_for_every_platform(self):
        self.assertEqual(sorted(self.keymaps()), ["Default (Linux).sublime-keymap",
                                                  "Default (OSX).sublime-keymap",
                                                  "Default (Windows).sublime-keymap"])

    def test_every_key_binding_only_works_in_the_practice_file(self):
        # Package Control doesn't accept key bindings that apply everywhere.
        # Sublime Text checks a setting context itself, without calling the
        # plugin, so these bindings cost nothing outside the practice file.
        practice = {"key": "setting.sublime_tutor_practice", "operator": "equal", "operand": True}
        for name, bindings in self.keymaps().items():
            for binding in bindings:
                with self.subTest(keymap=name, keys=binding["keys"]):
                    self.assertEqual(binding["context"][0], practice)
                    self.assertGreaterEqual(len(binding["context"]), 2)

    def test_observers_match_the_shortcut_table(self):
        table = tutorial.load_shortcuts()
        names = {"osx": "OSX", "windows": "Windows", "linux": "Linux"}
        skills = [s.id for ch in course.CHAPTERS for s in ch.skills]
        for platform, file_name in names.items():
            shortcuts = keys.Shortcuts(table, platform)
            bindings = sublime_json.load(repo_path("Default (%s).sublime-keymap" % file_name))
            observed = {}
            for b in bindings:
                ctx = b["context"][1]
                if ctx["key"] == "sublime_tutor.pressed":
                    observed.setdefault(ctx["operand"], set()).add(keys.normalize_keys(b["keys"]))
            with self.subTest(platform=platform):
                self.assertEqual(sorted(observed), sorted(skills))
                for ch in course.CHAPTERS:
                    for skill in ch.skills:
                        wanted = {keys.normalize_keys(shortcuts.keys(name))
                                  for name in (skill.id,) + skill.alternates
                                  if shortcuts.keys(name)}
                        self.assertEqual(observed[skill.id], wanted, skill.id)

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
        keymaps = [e for e in entries if e["args"]["base_file"].endswith(".sublime-keymap")]
        settings = [e for e in entries if e["args"]["base_file"].endswith(".sublime-settings")]
        self.assertEqual(len(keymaps), 2)
        self.assertEqual(len(settings), 2)
        for entry in keymaps:
            with self.subTest(caption=entry["caption"]):
                self.assertEqual(entry["args"]["base_file"], base_file)
                self.assertEqual(entry["args"]["user_file"], user_file)
        for entry in settings:
            with self.subTest(caption=entry["caption"]):
                self.assertEqual(entry["args"]["base_file"],
                                 "${packages}/Sublime Tutor/Sublime Tutor.sublime-settings")
                self.assertTrue(os.path.isfile(repo_path("Sublime Tutor.sublime-settings")))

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
        # edit_settings is built into Sublime Text; the plugin runs
        # sublime_tutor_replace itself
        self.assertEqual(used - {"edit_settings"}, defined - {"sublime_tutor_replace"})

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

    def test_zipped_install(self):
        # The coach reads its files with sublime.load_resource and writes only
        # to the cache and Packages/User, so the package can stay zipped
        self.assertFalse(os.path.exists(repo_path(".no-sublime-package")))
        for path in self.plugin_files():
            text = read(path)
            with self.subTest(file=os.path.relpath(path, ROOT)):
                self.assertNotIn("__file__", text)
                for match in re.findall(r"packages_path\(\)[^\n]*", text):
                    self.assertIn('"User"', match)

    def installed_files(self):
        """The files Package Control installs: tracked, and not export-ignore."""
        try:
            tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True,
                                     capture_output=True).stdout.decode().split("\0")
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git is not available")
        tracked = [f for f in tracked if f]
        paths = set(tracked)
        for f in tracked:
            parts = f.split("/")
            paths |= {"/".join(parts[:i]) for i in range(1, len(parts))}
        result = subprocess.run(["git", "check-attr", "export-ignore", "--stdin", "-z"], cwd=ROOT,
                                input="\0".join(sorted(paths)).encode(), capture_output=True,
                                check=True).stdout.decode().split("\0")
        ignored = {result[i] for i in range(0, len(result) - 2, 3) if result[i + 2] == "set"}
        return {f for f in tracked
                if not any("/".join(f.split("/")[:i]) in ignored
                           for i in range(1, f.count("/") + 2))}

    def test_install_holds_every_file_the_plugin_reads(self):
        installed = self.installed_files()
        needed = {"sublime_tutor.py", ".python-version", "messages.json",
                  "Main.sublime-menu", "Default.sublime-commands", "Example.sublime-keymap",
                  "Sublime Tutor.sublime-settings"}
        needed |= {"Default (%s).sublime-keymap" % n for n in ("OSX", "Windows", "Linux")}
        needed |= {os.path.relpath(p, ROOT).replace(os.sep, "/") for p in self.plugin_files()}
        needed |= set(sublime_json.load(repo_path("messages.json")).values())
        # Resources the coach loads by name: "Packages/%s/<path>" % PACKAGE
        for path in self.plugin_files():
            needed |= set(re.findall(r'"Packages/%s/([^"]+)"', read(path)))
        self.assertTrue(needed)
        self.assertEqual(sorted(needed - installed), [])

    def test_install_leaves_out_development_files(self):
        installed = self.installed_files()
        for prefix in ("tests/", "tools/", "docs/", "source/tutorial/", ".github/"):
            with self.subTest(folder=prefix):
                self.assertEqual([f for f in installed if f.startswith(prefix)], [])

    def plugin_files(self):
        files = [repo_path("sublime_tutor.py")]
        files += sorted(os.path.join(repo_path("tutor"), f) for f in os.listdir(repo_path("tutor"))
                        if f.endswith(".py"))
        return files

    def test_plugin_runs_on_python_3_8(self):
        # The plugin host for .python-version 3.8 is Python 3.8 or later
        for path in self.plugin_files():
            with self.subTest(file=os.path.relpath(path, ROOT)):
                ast.parse(read(path), feature_version=(3, 8))

    def test_only_the_driver_and_plugin_import_sublime(self):
        # Everything else is pure Python, so the tests can run it
        for path in self.plugin_files():
            name = os.path.relpath(path, ROOT)
            imports = set()
            for node in ast.walk(ast.parse(read(path))):
                if isinstance(node, ast.Import):
                    imports |= {a.name for a in node.names}
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imports.add(node.module)
            with self.subTest(file=name):
                if name in ("sublime_tutor.py", os.path.join("tutor", "driver.py")):
                    continue
                self.assertFalse(imports & {"sublime", "sublime_plugin"}, imports)


if __name__ == "__main__":
    unittest.main()
