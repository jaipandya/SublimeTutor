"""Every shortcut in source/shortcuts.json must exist in Sublime Text itself.

The reference is the Default package that ships with Sublime Text. It holds
the key bindings, mouse bindings, menus and command palette of all three
platforms, so the Windows and Linux lessons are checked on any machine.
"""
import plistlib
import sys
import unittest

from support import default_pkg, package_keymap, repo_path, sublime_json, tutorial

TABLE = tutorial.load_shortcuts()
MAC_TEXT_BINDINGS = "/System/Library/Frameworks/AppKit.framework/Resources/StandardKeyBinding.dict"


def entries(section):
    for name, entry in sorted(TABLE[section].items()):
        if name.startswith("_"):
            continue
        for platform in tutorial.PLATFORMS:
            spec = tutorial.resolve(entry, platform)
            if spec is not None:
                yield name, platform, spec


def args_match(wanted, actual):
    """True when every wanted argument has the same value in actual."""
    actual = actual or {}
    return all(k in actual and actual[k] == v for k, v in wanted.items())


def context_panel(binding):
    for item in binding.get("context", []):
        if item.get("key") == "panel":
            return item.get("operand")
    return None


def find_binding(keymap, spec):
    """Index of the binding that matches spec, or None."""
    keys = tutorial.normalize_keys(spec["keys"])
    for index, binding in enumerate(keymap):
        if tutorial.normalize_keys(binding.get("keys", [])) != keys:
            continue
        if binding.get("command") != spec["command"]:
            continue
        if not args_match(spec.get("args", {}), binding.get("args")):
            continue
        if spec.get("context_panel") and context_panel(binding) != spec["context_panel"]:
            continue
        return index
    return None


class KeyBindingTests(unittest.TestCase):

    def test_bindings_exist_in_sublime_text(self):
        pkg = default_pkg()
        keymaps = {p: pkg.keymap(p) for p in tutorial.PLATFORMS}
        checked = 0
        for name, platform, spec in entries("keys"):
            if spec.get("source") in ("macos", "package"):
                continue
            with self.subTest(shortcut=name, platform=platform):
                keymap = keymaps[platform]
                index = find_binding(keymap, spec)
                self.assertIsNotNone(index, "%s %s %s not bound in Default keymap" % (
                    platform, spec["keys"], spec["command"]))
                # A later binding for the same keys without a context would win
                keys = tutorial.normalize_keys(spec["keys"])
                for later in keymap[index + 1:]:
                    if (tutorial.normalize_keys(later.get("keys", [])) == keys
                            and "context" not in later
                            and "context" not in keymap[index]):
                        self.assertEqual(later.get("command"), spec["command"],
                                         "%s is overridden by a later binding" % name)
                checked += 1
        self.assertGreater(checked, 100)

    def test_package_bindings_exist_in_this_package(self):
        for name, platform, spec in entries("keys"):
            if spec.get("source") != "package":
                continue
            with self.subTest(shortcut=name, platform=platform):
                self.assertIsNotNone(find_binding(package_keymap(platform), spec))

    def test_package_bindings_do_not_clash_with_defaults(self):
        pkg = default_pkg()
        for platform in tutorial.PLATFORMS:
            defaults = {tutorial.normalize_keys(b.get("keys", [])) for b in pkg.keymap(platform)}
            for binding in package_keymap(platform):
                with self.subTest(platform=platform, keys=binding["keys"]):
                    self.assertNotIn(tutorial.normalize_keys(binding["keys"]), defaults)

    def test_macos_text_system_keys_are_only_used_on_macos(self):
        for name, platform, spec in entries("keys"):
            if spec.get("source") == "macos":
                with self.subTest(shortcut=name):
                    self.assertEqual(platform, "osx")
                    self.assertIn("selector", spec)

    def test_macos_text_system_keys_are_not_rebound_by_sublime_text(self):
        keymap = default_pkg().keymap("osx")
        bound = {tutorial.normalize_keys(b.get("keys", [])) for b in keymap}
        for name, platform, spec in entries("keys"):
            if spec.get("source") == "macos":
                with self.subTest(shortcut=name):
                    self.assertNotIn(tutorial.normalize_keys(spec["keys"]), bound)

    @unittest.skipUnless(sys.platform == "darwin", "needs macOS")
    def test_macos_text_system_keys_match_appkit(self):
        with open(MAC_TEXT_BINDINGS, "rb") as handle:
            appkit = plistlib.load(handle)
        for name, platform, spec in entries("keys"):
            if spec.get("source") == "macos":
                with self.subTest(shortcut=name):
                    self.assertEqual(len(spec["keys"]), 1)
                    self.assertEqual(appkit.get(appkit_key(spec["keys"][0])), spec["selector"])


APPKIT_MODIFIERS = {"ctrl": "^", "alt": "~", "shift": "$", "super": "@"}
APPKIT_KEYS = {"backspace": "\x7f", "delete": "", "up": "",
               "down": "", "left": "", "right": ""}


def appkit_key(key):
    """'alt+backspace' -> '~\\x7f', the form used by StandardKeyBinding.dict."""
    *modifiers, main = key.split("+")
    prefix = "".join(APPKIT_MODIFIERS[m] for m in ("ctrl", "alt", "shift", "super") if m in modifiers)
    return prefix + APPKIT_KEYS.get(main, main)


class MouseBindingTests(unittest.TestCase):

    def test_mouse_bindings_exist_in_sublime_text(self):
        pkg = default_pkg()
        for name, platform, spec in entries("mouse"):
            with self.subTest(mouse=name, platform=platform):
                found = False
                for binding in pkg.mousemap(platform):
                    if (binding.get("button") == spec["button"]
                            and sorted(binding.get("modifiers", [])) == sorted(spec.get("modifiers", []))
                            and binding.get("press_command") == spec["press_command"]
                            and args_match(spec.get("press_args", {}), binding.get("press_args"))
                            and ("count" not in spec or binding.get("count", 1) == spec["count"])):
                        found = True
                self.assertTrue(found, "%s %s not in Default mousemap" % (platform, name))


def menu_item_visible(item, platform):
    wanted = item.get("platform")
    if not wanted:
        return True
    name = {"osx": "OSX", "windows": "Windows", "linux": "Linux"}[platform]
    if wanted.startswith("!"):
        return wanted[1:] != name
    return wanted == name


def menu_has_path(menu, path, platform):
    for item in menu:
        if item.get("caption") == path[0] and menu_item_visible(item, platform):
            if len(path) == 1:
                return True
            if menu_has_path(item.get("children", []), path[1:], platform):
                return True
    return False


class MenuAndPaletteTests(unittest.TestCase):

    def test_menu_paths_exist(self):
        pkg = default_pkg()
        main_menu = pkg.main_menu()
        own_menu = sublime_json.load(repo_path("Main.sublime-menu"))
        for name, platform, spec in entries("menus"):
            with self.subTest(menu=name, platform=platform):
                if spec.get("source") == "package":
                    top = [m for m in main_menu if m.get("caption") == spec["path"][0]]
                    self.assertEqual(len(top), 1)
                    own = [m for m in own_menu if m.get("id") == top[0].get("id")]
                    self.assertTrue(own, "no menu with id %r" % top[0].get("id"))
                    self.assertTrue(menu_has_path(own[0]["children"], spec["path"][1:], platform))
                else:
                    self.assertTrue(menu_has_path(main_menu, spec["path"], platform),
                                    " > ".join(spec["path"]))

    def test_palette_entries_exist(self):
        default_captions = {c.get("caption") for c in default_pkg().commands()}
        own_captions = {c.get("caption") for c in sublime_json.load(repo_path("Default.sublime-commands"))}
        for name, platform, spec in entries("palette"):
            with self.subTest(palette=name):
                captions = own_captions if spec.get("source") == "package" else default_captions
                self.assertIn(spec["caption"], captions)


class TableTests(unittest.TestCase):

    def test_every_entry_renders_on_some_platform(self):
        for section in ("keys", "mouse", "menus", "palette"):
            for name, entry in TABLE[section].items():
                if name.startswith("_"):
                    continue
                with self.subTest(entry=name):
                    self.assertTrue(any(tutorial.resolve(entry, p) for p in tutorial.PLATFORMS))

    def test_vars_cover_every_platform(self):
        names = [set(TABLE["vars"][p]) for p in tutorial.PLATFORMS]
        self.assertEqual(names[0], names[1])
        self.assertEqual(names[0], names[2])

    def test_key_formatting(self):
        self.assertEqual(tutorial.format_keys(["super+shift+p"], "osx"), "Cmd + Shift + P")
        self.assertEqual(tutorial.format_keys(["alt+delete"], "osx"), "Fn + Option + Delete")
        self.assertEqual(tutorial.format_keys(["alt+backspace"], "osx"), "Option + Delete")
        self.assertEqual(tutorial.format_keys(["ctrl+backspace"], "linux"), "Ctrl + Backspace")
        self.assertEqual(tutorial.format_keys(["super+k", "super+u"], "osx"), "Cmd + K, Cmd + U")
        self.assertEqual(tutorial.format_keys(["alt+shift+-"], "windows"), "Alt + Shift + -")
        self.assertEqual(tutorial.format_keys(["ctrl+alt+enter"], "osx"), "Ctrl + Option + Return")
        self.assertEqual(tutorial.code_span("Ctrl + `"), "`` Ctrl + ` ``")

    def test_key_normalisation(self):
        self.assertEqual(tutorial.normalize_key("alt+super+g"), tutorial.normalize_key("super+alt+g"))
        self.assertEqual(tutorial.normalize_key("ctrl+/"), tutorial.normalize_key("ctrl+forward_slash"))
        self.assertEqual(tutorial.normalize_key("ctrl+`"), tutorial.normalize_key("ctrl+backquote"))


if __name__ == "__main__":
    unittest.main()
