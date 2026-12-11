"""Shared helpers for the test suite."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)

import default_package  # noqa: E402
import sublime_json  # noqa: E402
import tutorial  # noqa: E402

_PACKAGE = []


def default_pkg():
    """The installed Default.sublime-package, or skip the test."""
    if not _PACKAGE:
        path = default_package.find()
        _PACKAGE.append(default_package.DefaultPackage(path) if path else None)
    if _PACKAGE[0] is None:
        raise unittest.SkipTest(
            "Sublime Text's Default.sublime-package was not found; install "
            "Sublime Text or set SUBLIME_DEFAULT_PACKAGE")
    return _PACKAGE[0]


def repo_path(*parts):
    return os.path.join(ROOT, *parts)


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def package_keymap(platform):
    """The package's example key bindings, the same on every platform.

    Package Control doesn't accept packages that add global key bindings, so
    Sublime Tutor only ships an example that users copy into their own file.
    """
    return sublime_json.load(repo_path("Example.sublime-keymap"))


def generated_files(platform, table=None):
    """{relative path: text} of a platform's generated lessons."""
    root = tutorial.output_dir(platform, table)
    files = {}
    for folder, _, names in os.walk(root):
        for name in names:
            full = os.path.join(folder, name)
            files[os.path.relpath(full, root).replace(os.sep, "/")] = read(full)
    return files
