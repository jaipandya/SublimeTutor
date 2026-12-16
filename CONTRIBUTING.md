Contributing to Sublime Tutor
==============================

Thank you for helping to improve Sublime Tutor! This page explains how the
repository is organized and how to check your changes.


How the coach is made
----------------------

Sublime Tutor 3 is an interactive coach. Its code is in `tutor/`, and most
of it is plain Python that runs without Sublime Text, so it can be tested:

* `course.py` - the chapters and the words: what each shortcut does, why it
  is worth learning, a habit, and a hint that doesn't give the keys away.
* `drills.py` - makes the exercises, from real files for each kind of work
  (Python, web, ops), and checks them.
* `edits.py` - what each shortcut does to the text, so an exercise knows the
  result it wants. Each one is checked against the real command (see below).
* `questions.py`, `leitner.py` - quiz questions and spaced repetition.
* `flow.py` - the coach: what happens on each screen and after each try.
* `render.py` - draws the coach panel from a small design system: spacing,
  type and color tokens, and a few components. Screens use only those.
* `driver.py` and `sublime_tutor.py` - the thin part that talks to Sublime
  Text: it loads exercises into the practice file and tells the coach what
  you did.

The coach notices key presses with key bindings that ask the plugin and then
let the key through to Sublime Text's own binding. They are generated, with
the rest of the key bindings, by `python3 tools/build.py`.

Every shortcut in `source/shortcuts.json` is either taught by a chapter or
listed in `course.NOT_TAUGHT` with the reason; a test checks it.

### Checking against the real editor

`tools/live_test.py` runs every generated exercise through the real
commands, then plays a chapter with real key presses.

On macOS it drives your own Sublime Text:

    python3 tools/live_test.py --chapter lines --track mix --shots /tmp/shots

It needs the Accessibility permission for your terminal, takes over the
keyboard while it runs, and restores your progress when it ends. Don't type
while it runs. Keys that other programs often take (see `Skill.clash`) are run
as commands instead of pressed.

On Linux it runs in Docker, in an X server of its own, so it needs nothing
but Docker and leaves your desktop alone:

    tools/linux_live_test.sh                  # every chapter
    tools/linux_live_test.sh find:web goto:ops

There is no Windows runner yet: on Windows the key table is checked against
Sublime Text's own Windows key bindings by the unit tests.


How the 2.0 lessons are made
-----------------------------

All changes, for every platform, go to the `main` branch.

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
2. Tag the release with a plain version number, such as `3.0.0`.

Version 3 needs Sublime Text 4 build 4213 or later, so builds 4000 to 4212
keep 2.x. `"tags": true` takes the highest plain version tag, which would be
3.x, so 2.x is offered to the older builds through a prefix:

1. Merge `v3` into `main` and push it, without a 3.x tag. Package Control's
   automatic review checks the tip of `main`; untagged, it only notes that
   the latest version is behind, and no user is offered the new code yet.
2. Tag 2.0.1's commit again as `st4000-2.0.1` and push that tag.
3. Change the channel entry in `repository/s.json` of
   `sublimehq/package_control_channel`:

```json
"releases": [
    {"sublime_text": "3000 - 3999", "platforms": "osx", "tags": "osx-"},
    {"sublime_text": "3065 - 3999", "platforms": "windows", "tags": "win-"},
    {"sublime_text": "3000 - 3999", "platforms": "linux", "tags": "linux-"},
    {"sublime_text": "4000 - 4212", "tags": "st4000-"},
    {"sublime_text": ">=4213", "tags": true}
]
```

4. Only once that change is merged, tag the tip of `main` `3.0.0` and push
   it. While the channel still says `">=4000", "tags": true`, a `3.0.0` tag
   would be offered to builds 4000 to 4212, where it would only say that
   it needs a newer build (see `MIN_BUILD` in `sublime_tutor.py`). Fix
   anything the review finds on `main` before this tag exists.

Before step 1, check what that review will see: `st_package_reviewer`
(`pip install st-package-reviewer`) on a `git archive` of the tree should
report no failures. The channel runs a newer reviewer,
`kaste/st_package_reviewer`, with more rules (`rules.md` there lists them),
such as key bindings without a context, a process started without hiding
its window on Windows, and a missing Package Settings menu entry.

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
