"""Locate and read Sublime Text's built-in Default package.

The package ships with every Sublime Text install and holds the default key
bindings, mouse bindings, menus and command palette entries for all three
platforms. The tests compare the tutorial against it, so nothing in the
tutorial depends on memory or third party cheat sheets.

Set SUBLIME_DEFAULT_PACKAGE to the path of Default.sublime-package to use a
specific install.
"""
import os
import sys
import zipfile

from sublime_json import loads

CANDIDATES = [
    "/Applications/Sublime Text.app/Contents/MacOS/Packages",
    os.path.expanduser("~/Applications/Sublime Text.app/Contents/MacOS/Packages"),
    "/opt/sublime_text/Packages",
    "/usr/lib/sublime-text/Packages",
    os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Sublime Text", "Packages"),
]

# Sublime Text file names use these platform names
PLATFORM_FILE_NAMES = {"osx": "OSX", "windows": "Windows", "linux": "Linux"}


def find():
    """Return the path of Default.sublime-package, or None."""
    explicit = os.environ.get("SUBLIME_DEFAULT_PACKAGE")
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    for folder in CANDIDATES:
        path = os.path.join(folder, "Default.sublime-package")
        if os.path.isfile(path):
            return path
    return None


def find_changelog(package_path):
    """Return the build number from changelog.txt next to the package."""
    install_dir = os.path.dirname(os.path.dirname(package_path))
    for name in ("changelog.txt", os.path.join("MacOS", "changelog.txt")):
        path = os.path.join(install_dir, name)
        if os.path.isfile(path):
            return path
    return None


class DefaultPackage:
    def __init__(self, path):
        self.path = path
        self._zip = zipfile.ZipFile(path)

    def read(self, name):
        return loads(self._zip.read(name).decode("utf-8"))

    def keymap(self, platform):
        return self.read("Default (%s).sublime-keymap" % PLATFORM_FILE_NAMES[platform])

    def mousemap(self, platform):
        return self.read("Default (%s).sublime-mousemap" % PLATFORM_FILE_NAMES[platform])

    def main_menu(self):
        return self.read("Main.sublime-menu")

    def commands(self):
        return self.read("Default.sublime-commands")


if __name__ == "__main__":
    print(find() or "Default.sublime-package not found")
    sys.exit(0)
