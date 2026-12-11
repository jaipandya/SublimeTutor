#!/usr/bin/env python3
"""Generate the lessons in tutorial/ and the package's key bindings.

    python3 tools/build.py          write the generated files
    python3 tools/build.py --check  fail if they are out of date
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import keymaps  # noqa: E402
import tutorial  # noqa: E402


def existing_outputs(table):
    found = set()
    for platform in tutorial.PLATFORMS:
        root = tutorial.output_dir(platform, table)
        for folder, _, files in os.walk(root):
            for name in files:
                if not name.endswith(".sublime-workspace"):  # Sublime Text's session
                    found.add(os.path.join(folder, name))
    return found


def main(argv):
    check = "--check" in argv
    table = tutorial.load_shortcuts()
    try:
        wanted = tutorial.render_all(table)
        wanted.update(keymaps.render_all(table))
    except tutorial.TemplateError as error:
        print("error: %s" % error, file=sys.stderr)
        return 2

    stale = existing_outputs(table) - set(wanted)
    changed = []
    for path, text in sorted(wanted.items()):
        current = None
        if os.path.exists(path):
            with io.open(path, encoding="utf-8", newline="") as handle:
                current = handle.read()
        if current != text:
            changed.append(path)
            if not check:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(text)
    if not check:
        for path in stale:
            os.remove(path)

    relative = lambda p: os.path.relpath(p, tutorial.ROOT)  # noqa: E731
    if check:
        problems = [("out of date", p) for p in changed] + [("not generated", p) for p in sorted(stale)]
        for reason, path in problems:
            print("%s: %s" % (reason, relative(path)), file=sys.stderr)
        if problems:
            print("Run: python3 tools/build.py", file=sys.stderr)
            return 1
        print("Generated lessons and key bindings are up to date.")
        return 0
    for path in changed:
        print("wrote %s" % relative(path))
    for path in sorted(stale):
        print("removed %s" % relative(path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
