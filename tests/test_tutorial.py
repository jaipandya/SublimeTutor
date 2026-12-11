"""Checks on the generated lessons in tutorial/<platform>/."""
import os
import re
import subprocess
import sys
import unittest

from support import ROOT, generated_files, read, repo_path, tutorial

TABLE = tutorial.load_shortcuts()
FILES = {p: generated_files(p, TABLE) for p in tutorial.PLATFORMS}

CODE_SPAN = re.compile(r"(`+)\s?(.+?)\s?\1")
FENCE = re.compile(r"^\s*```")
CHAPTER_FILE = re.compile(r"\b(chapter_\d+(?:_\d+)?\.(?:md|rb))\b")

# Names that only make sense on one platform family
FOREIGN_KEY_NAMES = {
    "osx": {"Alt", "Enter", "Backspace", "Win", "Super", "Ctrl + Alt"},
    "windows": {"Cmd", "Command", "Option", "Return", "Fn"},
    "linux": {"Cmd", "Command", "Option", "Return", "Fn"},
}
KEY_WORDS = {
    "Cmd", "Ctrl", "Option", "Alt", "Shift", "Fn", "Win", "Super", "Return",
    "Enter", "Esc", "Tab", "Space", "Delete", "Backspace", "Home", "End", "Up",
    "Down", "Left", "Right", "Page Up", "Page Down", "Click", "Drag",
    "Right-Click", "Right-Button Drag", "Middle-Click", "Middle-Button Drag",
}


def prose_lines(text):
    """Lines outside fenced code blocks."""
    in_fence = False
    for number, line in enumerate(text.split("\n"), 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield number, line


def code_spans(text):
    """Code spans outside fenced code blocks."""
    prose = "\n".join(line for _, line in prose_lines(text))
    return [m.group(2) for m in CODE_SPAN.finditer(prose)]


def is_key_name(part):
    return part in KEY_WORDS or re.match(r"^(F\d{1,2}|[A-Z0-9]|[\[\]/.,;`=-])$", part)


def looks_like_shortcut(span):
    """True for spans like `Cmd + P` or `Ctrl + K, Ctrl + U`."""
    presses = [p.strip() for p in span.split(",")]
    parts = [k.strip() for p in presses for k in p.split(" + ")]
    if not all(is_key_name(p) for p in parts):
        return False
    return len(parts) > 1 or parts[0] in KEY_WORDS - {"Click", "Drag"}


def chapter_order(names):
    """Lesson files in reading order."""
    def key(name):
        return [int(n) for n in re.findall(r"\d+", name)]
    return sorted((n for n in names if re.match(r"^chapter_\d+(_\d+)?\.md$", n)), key=key)


def is_subsequence(query, text):
    position = 0
    for char in query.lower():
        position = text.lower().find(char, position) + 1
        if position == 0:
            return False
    return True


class GeneratedFilesTests(unittest.TestCase):

    def test_generated_files_are_up_to_date(self):
        result = subprocess.run(
            [sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_every_platform_has_the_same_files(self):
        names = [set(FILES[p]) for p in tutorial.PLATFORMS]
        self.assertEqual(names[0], names[1])
        self.assertEqual(names[0], names[2])
        self.assertIn("README.md", names[0])
        self.assertIn("sublimetutor.sublime-project", names[0])

    def test_no_template_syntax_left(self):
        for platform, files in FILES.items():
            for name, text in files.items():
                with self.subTest(platform=platform, file=name):
                    self.assertIsNone(tutorial.ANY_TEMPLATE_SYNTAX.search(text))

    def test_templates_do_not_type_shortcuts(self):
        """Shortcuts must come from the table, so the tests can check them."""
        for relative in tutorial.template_files():
            text = read(os.path.join(tutorial.SOURCE_DIR, relative))
            for span in code_spans(text):
                with self.subTest(file=relative, span=span):
                    self.assertFalse(looks_like_shortcut(span) and " + " in span,
                                     "use a {{key:...}} token instead")


class ShortcutSpellingTests(unittest.TestCase):

    def allowed(self, platform):
        spans = {CODE_SPAN.fullmatch(s).group(2) for s in tutorial.known_spans(platform, TABLE)}
        # A chord such as `Cmd + K, Cmd + U` may be explained press by press
        parts = {p.strip() for s in spans for p in s.split(",")}
        singles = {"Esc", "Tab", "Up", "Down", "Left", "Right", "Shift"}
        singles |= {TABLE["vars"][platform][v] for v in ("primary", "alt", "enter", "backspace")}
        return spans | parts | singles

    def test_every_shortcut_is_a_real_binding(self):
        for platform, files in FILES.items():
            allowed = self.allowed(platform)
            for name, text in files.items():
                if not name.endswith(".md"):
                    continue
                for span in code_spans(text):
                    if looks_like_shortcut(span):
                        with self.subTest(platform=platform, file=name, span=span):
                            self.assertIn(span, allowed)

    def test_no_keys_from_other_platforms(self):
        for platform, files in FILES.items():
            for name, text in files.items():
                spans = code_spans(text) if name.endswith(".md") else re.findall(r"`([^`]+)`", text)
                for span in spans:
                    if not looks_like_shortcut(span):
                        continue
                    for foreign in FOREIGN_KEY_NAMES[platform]:
                        with self.subTest(platform=platform, file=name, span=span):
                            self.assertNotRegex(span, r"\b%s\b" % re.escape(foreign))

    def test_ruby_comments_use_platform_keys(self):
        for platform, files in FILES.items():
            text = files["code/chapter_1.rb"]
            for foreign in FOREIGN_KEY_NAMES[platform] - {"Enter", "Return"}:
                with self.subTest(platform=platform, key=foreign):
                    self.assertNotRegex(text, r"`[^`]*\b%s\b[^`]*`" % foreign)


class NavigationTests(unittest.TestCase):

    def test_referenced_files_exist(self):
        for platform, files in FILES.items():
            names = {os.path.basename(n) for n in files}
            for name, text in files.items():
                for referenced in CHAPTER_FILE.findall(text):
                    with self.subTest(platform=platform, file=name, ref=referenced):
                        self.assertIn(referenced, names)

    def test_every_lesson_points_to_the_next_one(self):
        for platform, files in FILES.items():
            order = chapter_order(files)
            # chapter_1.md leads to the Ruby file, which leads to chapter_2.md
            chain = ["README.md"] + order[:1] + ["code/chapter_1.rb"] + order[1:]
            for current, following in zip(chain, chain[1:]):
                with self.subTest(platform=platform, file=current):
                    text = files[current]
                    target = os.path.basename(following)
                    stem = os.path.splitext(target)[0]
                    queries = re.findall(r"type `([^`]+)`", text, re.I)
                    self.assertTrue(
                        stem in text or any(is_subsequence(q, target) for q in queries),
                        "%s does not lead to %s" % (current, following))
            self.assertEqual(order[-1], "chapter_8.md")

    def test_fuzzy_queries_match_their_files(self):
        cases = [("README.md", "c1md", "chapter_1.md"),
                 ("chapter_1.md", "c1rb", "chapter_1.rb"),
                 ("chapter_2.md", "c21", "chapter_2_1.md"),
                 ("chapter_4_8.md", "c1rb@bar2", "chapter_1.rb"),
                 ("chapter_4_8.md", "c1rb:27", "chapter_1.rb")]
        for platform, files in FILES.items():
            for name, query, target in cases:
                with self.subTest(platform=platform, query=query):
                    self.assertIn("`%s`" % query, files[name])
                    self.assertTrue(is_subsequence(re.split("[@:#]", query)[0], target))

    def test_goto_line_numbers_in_the_ruby_exercise(self):
        for platform, files in FILES.items():
            lines = files["code/chapter_1.rb"].split("\n")
            with self.subTest(platform=platform):
                self.assertIn("`23`", files["code/chapter_1.rb"])
                self.assertIn("`27`", files["code/chapter_1.rb"])
                self.assertEqual(lines[22].strip(), 'p "bar1"')
                self.assertEqual(lines[26].strip(), 'p "bar2"')
                self.assertIn("def bar2", files["code/chapter_1.rb"])

    def test_contents_lists_every_module_and_unit(self):
        for platform, files in FILES.items():
            contents = files["contents.md"]
            sections = re.split(r"\n(?=\d+\. .+\n-+\n)", contents)[1:]
            modules = [n for n in chapter_order(files) if re.match(r"^chapter_\d+\.md$", n)]
            with self.subTest(platform=platform):
                self.assertEqual(len(sections), len(modules))
            for number, section in enumerate(sections, 1):
                units = len([n for n in files if re.match(r"^chapter_%d_\d+\.md$" % number, n)])
                items = len(re.findall(r"^\d+\.\s", section, re.M)) - 1  # minus the heading
                with self.subTest(platform=platform, module=number):
                    self.assertIn("`chapter_%d.md`" % number, section)
                    if units:
                        self.assertEqual(items, units)


class FormattingTests(unittest.TestCase):

    def test_heading_underlines_match_titles(self):
        for platform, files in FILES.items():
            for name, text in files.items():
                if not name.endswith(".md"):
                    continue
                previous = None
                for number, line in prose_lines(text):
                    if re.match(r"^(=+|-+)$", line) and previous and previous.strip():
                        with self.subTest(platform=platform, file=name, line=number):
                            self.assertEqual(len(line), len(previous))
                    previous = line

    def test_lines_fit_the_ruler(self):
        for platform, files in FILES.items():
            for name, text in files.items():
                lines = prose_lines(text) if name.endswith(".md") else enumerate(text.split("\n"), 1)
                for number, line in lines:
                    if line.startswith("    ") and name.endswith(".md"):
                        continue  # indented code
                    if "Lorem ipsum" in line:
                        continue  # the wrap exercise
                    with self.subTest(platform=platform, file=name, line=number):
                        self.assertLessEqual(len(line), 80, line)

    def test_files_end_with_one_newline_and_no_trailing_spaces(self):
        for platform, files in FILES.items():
            for name, text in files.items():
                with self.subTest(platform=platform, file=name):
                    self.assertTrue(text.endswith("\n") and not text.endswith("\n\n\n"))
                    self.assertNotRegex(text, r"[ \t]+\n")
                    if not name.endswith(".sublime-project"):
                        self.assertNotIn("\t", text)

    def test_fenced_code_blocks_are_closed(self):
        for platform, files in FILES.items():
            for name, text in files.items():
                with self.subTest(platform=platform, file=name):
                    self.assertEqual(len(re.findall(r"^\s*```", text, re.M)) % 2, 0)


class TableUsageTests(unittest.TestCase):

    def test_every_table_entry_is_used(self):
        templates = "\n".join(read(os.path.join(tutorial.SOURCE_DIR, t)) for t in tutorial.template_files())
        used = set(tutorial.TOKEN.findall(templates))
        for kind, section in (("key", "keys"), ("mouse", "mouse"), ("menu", "menus"), ("palette", "palette")):
            for name in TABLE[section]:
                if not name.startswith("_"):
                    with self.subTest(entry=name):
                        self.assertIn((kind, name), used)


if __name__ == "__main__":
    unittest.main()
