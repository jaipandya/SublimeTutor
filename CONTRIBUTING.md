Contributing to Sublime Tutor
==============================

Thank you for helping to improve Sublime Tutor! This page explains how the
repository is organized and how to check your changes.


How the lessons are made
-------------------------

All changes, for every platform, go to the `master` branch.

The tutorial is written once and generated for each platform:

* `source/tutorial/` holds the lessons, written as templates. **Edit these.**
* `source/shortcuts.json` lists every shortcut, mouse action, menu item and
  command palette entry the lessons mention, for macOS, Windows and Linux.
* `tutorial/macos/`, `tutorial/windows/` and `tutorial/linux/` are generated
  from the two above. **Don't edit them by hand**; they are committed so that
  the package works without a build step and the lessons can be read on
  GitHub.

Lessons never contain a shortcut typed out by hand. Instead, they name it:

    Press {{key:find}} to open the Find panel.

becomes `Cmd + F` on macOS and `Ctrl + F` on Windows and Linux. Other tokens
are `{{mouse:...}}`, `{{menu:...}}`, `{{palette:...}}` and `{{var:...}}`. Text
that only applies to some platforms goes between `{% if osx %}`,
`{% elif windows linux %}`, `{% else %}` and `{% endif %}` lines. See
`tools/tutorial.py` for the details.

After changing a lesson or the shortcut table, regenerate the lessons:

    python3 tools/build.py

The build also wraps paragraphs at 79 columns, so that the lessons fit the
ruler at column 80 whatever the length of the shortcuts.


Running the tests
------------------

The tests use only the Python standard library, plus two optional spelling
tools:

    python3 -m pip install -r requirements-dev.txt
    python3 -m unittest discover -s tests

The shortcut tests compare `source/shortcuts.json` with the key bindings,
mouse bindings, menus and command palette entries in the `Default` package
that ships with Sublime Text, so they need Sublime Text to be installed. If
it is installed somewhere unusual, point the tests at the package:

    SUBLIME_DEFAULT_PACKAGE=/path/to/Packages/Default.sublime-package \
        python3 -m unittest discover -s tests

The tests check, among other things, that:

* every shortcut exists in Sublime Text for that platform, and runs the
  command the lesson describes;
* the generated lessons are up to date, use only real shortcuts, and never
  mention keys from another platform (such as `Cmd` on Windows);
* every lesson leads to the next one, and every file it mentions exists;
* headings, line lengths and spelling are correct. Add new technical words
  to `tests/wordlist.txt`.


Releasing
----------

1. Add a release note in `messages/` and list it in `messages.json`.
2. Tag the release with a plain version number, such as `2.0.0`.

Releases up to 1.0.8 used platform prefixes, such as `osx-1.0.8` and
`win-1.0.8`, and target Sublime Text 3. Version 2.0.0 and later are written
for Sublime Text 4, so the Package Control channel entry should keep its
existing releases for Sublime Text 3 only, and serve the new tags to
Sublime Text 4:

```json
"releases": [
    {"sublime_text": "3000 - 3999", "platforms": "osx", "tags": "osx-"},
    {"sublime_text": "3065 - 3999", "platforms": "windows", "tags": "win-"},
    {"sublime_text": "3000 - 3999", "platforms": "linux", "tags": "linux-"},
    {"sublime_text": ">=4000", "tags": true}
]
```

Don't add platform-prefixed tags to new releases, or Sublime Text 3 users
would be offered lessons written for Sublime Text 4.
