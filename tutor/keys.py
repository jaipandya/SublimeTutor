"""Shortcuts from source/shortcuts.json, for each platform.

Shared by the lesson builder (tools/tutorial.py) and the coach, so a shortcut
is spelled the same way everywhere. Pure Python: no Sublime Text imports.
"""
import re

PLATFORMS = ("osx", "windows", "linux")

MODIFIER_ORDER = {
    "osx": ["ctrl", "super", "alt", "shift"],
    "windows": ["ctrl", "alt", "shift", "super"],
    "linux": ["ctrl", "alt", "shift", "super"],
}
MODIFIER_NAMES = {
    "osx": {"ctrl": "Ctrl", "super": "Cmd", "alt": "Option", "shift": "Shift"},
    "windows": {"ctrl": "Ctrl", "super": "Win", "alt": "Alt", "shift": "Shift"},
    "linux": {"ctrl": "Ctrl", "super": "Super", "alt": "Alt", "shift": "Shift"},
}
# The symbols printed on Mac keyboards and in macOS menus
MAC_SYMBOLS = {"ctrl": "⌃", "super": "⌘", "alt": "⌥", "shift": "⇧"}
KEY_NAMES = {
    "enter": {"osx": "Return", "windows": "Enter", "linux": "Enter"},
    "backspace": {"osx": "Delete", "windows": "Backspace", "linux": "Backspace"},
    # A Mac's forward delete is Fn + Delete on keyboards without that key
    "delete": {"osx": "Delete", "windows": "Delete", "linux": "Delete"},
    "escape": "Esc",
    "space": "Space",
    "tab": "Tab",
    "up": "Up",
    "down": "Down",
    "left": "Left",
    "right": "Right",
    "home": "Home",
    "end": "End",
    "pageup": "Page Up",
    "pagedown": "Page Down",
    "forward_slash": "/",
    "minus": "-",
    "backquote": "`",
}
# Arrows read better as symbols on a keycap
CAP_SYMBOLS = {"up": "↑", "down": "↓", "left": "←", "right": "→"}
# Different spellings Sublime Text accepts for the same key
KEY_ALIASES = {
    "/": "forward_slash",
    "-": "minus",
    "`": "backquote",
    "=": "equals",
    "+": "plus",
    "option": "alt",
    "command": "super",
    "cmd": "super",
    "control": "ctrl",
}
MOUSE_BUTTONS = {
    ("button1", "click"): "Click",
    ("button1", "drag"): "Drag",
    ("button2", "click"): "Right-Click",
    ("button2", "drag"): "Right-Button Drag",
    ("button3", "click"): "Middle-Click",
    ("button3", "drag"): "Middle-Button Drag",
}


class KeyError_(ValueError):
    """A shortcut that can't be shown, such as an unknown modifier."""


def resolve(entry, platform):
    """Return the entry's spec for a platform, or None if not available."""
    spec = {k: v for k, v in entry.items() if k not in PLATFORMS and k != "all"}
    spec.update(entry.get("all", {}))
    spec.update(entry.get(platform, {}))
    if not any(field in spec for field in ("keys", "button", "path", "caption")):
        return None
    return spec


def _split(key):
    parts = key.split("+")
    # A key that is itself "+" shows up as an empty last part
    if parts[-1] == "" and len(parts) > 1:
        parts = parts[:-2] + ["+"]
    return parts[:-1], parts[-1]


def normalize_key(key):
    """Canonical form of one key press, e.g. 'super+alt+g' -> 'alt+super+g'.

    Modifiers are sorted, and aliases like '/' and 'forward_slash' agree, so
    two spellings of the same key compare equal.
    """
    modifiers, main = _split(key.lower())
    modifiers = sorted(KEY_ALIASES.get(m, m) for m in modifiers)
    main = KEY_ALIASES.get(main, main)
    return "+".join(modifiers + [main])


def normalize_keys(keys):
    return tuple(normalize_key(k) for k in keys)


def _modifiers(modifiers, key, platform):
    modifiers = [KEY_ALIASES.get(m, m) for m in modifiers]
    unknown = set(modifiers) - set(MODIFIER_ORDER[platform])
    if unknown:
        raise KeyError_("unknown modifier %s in %r" % (sorted(unknown), key))
    return [m for m in MODIFIER_ORDER[platform] if m in modifiers]


def _main_name(main, platform):
    main = KEY_ALIASES.get(main, main)
    name = KEY_NAMES.get(main)
    if isinstance(name, dict):
        name = name[platform]
    if name is None:
        if re.match(r"^f\d{1,2}$", main) or len(main) == 1:
            name = main.upper()
        else:
            raise KeyError_("no display name for key %r" % main)
    return main, name


def format_key(key, platform):
    """One key press as text, e.g. 'Cmd + Shift + D'."""
    modifiers, main = _split(key)
    names = [MODIFIER_NAMES[platform][m] for m in _modifiers(modifiers, key, platform)]
    main, name = _main_name(main, platform)
    if platform == "osx" and main == "delete":
        names.insert(0, "Fn")
    return " + ".join(names + [name])


def format_keys(keys, platform):
    """A shortcut as text; a sequence is joined with commas."""
    return ", ".join(format_key(k, platform) for k in keys)


def keycaps(keys, platform):
    """A shortcut as keycap labels: one list of caps per key press.

    On a Mac, modifiers carry the symbol printed on the key, so the caps read
    like the keyboard: [['⌃ Ctrl', '⌘ Cmd', '↑']].
    """
    chords = []
    for key in keys:
        modifiers, main = _split(key)
        caps = []
        if platform == "osx" and KEY_ALIASES.get(main, main) == "delete":
            caps.append("Fn")
        for m in _modifiers(modifiers, key, platform):
            name = MODIFIER_NAMES[platform][m]
            caps.append("%s %s" % (MAC_SYMBOLS[m], name) if platform == "osx" else name)
        main, name = _main_name(main, platform)
        caps.append(CAP_SYMBOLS.get(main, name))
        chords.append(caps)
    return chords


def format_mouse(spec, platform):
    modifiers = [KEY_ALIASES.get(m, m) for m in spec.get("modifiers", [])]
    names = [MODIFIER_NAMES[platform][m] for m in MODIFIER_ORDER[platform] if m in modifiers]
    action = MOUSE_BUTTONS[(spec["button"], spec["action"])]
    return " + ".join(names + [action])


class Shortcuts:
    """The shortcut table for one platform."""

    def __init__(self, table, platform):
        self.table = table
        self.platform = platform

    def spec(self, name):
        entry = self.table["keys"].get(name)
        return resolve(entry, self.platform) if entry else None

    def keys(self, name):
        spec = self.spec(name)
        return spec["keys"] if spec and "keys" in spec else None

    def text(self, name):
        return format_keys(self.keys(name), self.platform)

    def caps(self, name):
        return keycaps(self.keys(name), self.platform)

    def command(self, name):
        """(command, args) that the shortcut runs."""
        spec = self.spec(name)
        return spec["command"], spec.get("args") or {}

    def matches(self, name, command, args):
        """Whether a command Sublime Text ran is this shortcut's command."""
        want, want_args = self.command(name)
        return command == want and all((args or {}).get(k) == v for k, v in want_args.items())
