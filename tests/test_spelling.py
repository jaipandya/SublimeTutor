"""Spelling and wording checks for everything a learner reads.

The dictionary check needs pyspellchecker and the codespell check needs
codespell (pip install -r requirements-dev.txt). Each check is skipped when its
tool is missing. Exercise blocks (fenced code) are skipped, because several
exercises contain deliberate typos for you to fix.
"""
import html
import os
import re
import shutil
import subprocess
import unittest

from support import ROOT, generated_files, read, repo_path, tutorial

try:
    from spellchecker import SpellChecker
except ImportError:  # pragma: no cover
    SpellChecker = None

WORDLIST = repo_path("tests", "wordlist.txt")
FENCE = re.compile(r"^\s*```")


def documents():
    """{name: text} of every document a reader sees."""
    docs = {}
    for platform in tutorial.PLATFORMS:
        for name, text in generated_files(platform).items():
            if name.endswith(".md"):
                docs["tutorial/%s/%s" % (platform, name)] = text
            elif name.endswith((".rb", ".js")):
                # Only the comments are prose
                comments = re.findall(r"^\s*(?:#|//) ?(.*)$", text, re.M)
                docs["tutorial/%s/%s" % (platform, name)] = "\n".join(comments)
    for name in ("README.md", "CONTRIBUTING.md", "CONTRIBUTORS.md"):
        if os.path.exists(repo_path(name)):
            docs[name] = read(repo_path(name))
    messages = repo_path("messages")
    for name in sorted(os.listdir(messages)):
        docs["messages/" + name] = read(os.path.join(messages, name))
    docs.update(coach_screens())
    return docs


def coach_screens():
    """The words on every screen the coach shows, without the code samples."""
    from test_coach import RenderTests  # noqa: E402 (plays a whole chapter)
    docs = {}
    player = RenderTests("test_placeholders")
    for platform in tutorial.PLATFORMS:
        for name, page in player.screens(platform):
            page = re.sub(r"<style>.*?</style>", "", page, flags=re.S)
            # Code isn't prose: file contents and names
            page = re.sub(r'<div class="code">(?:<div>.*?</div>)*</div>', "", page, flags=re.S)
            page = re.sub(r'<span class="code-inline">.*?</span>', "", page, flags=re.S)
            page = re.sub(r'<div class="code-line">.*?</div>', "", page, flags=re.S)
            page = re.sub(r'<span class="cap">.*?</span>', " ", page, flags=re.S)
            # Each block is its own sentence: the end of one row and the start of
            # the next are not a repeated word
            page = re.sub(r"</div>", " . ", page)
            text = html.unescape(re.sub(r"<[^>]+>", " ", page))
            docs["coach/%s/%s" % (platform, name)] = text
    return docs


def prose(text):
    """The text without fenced blocks, code spans, URLs and e-mail addresses."""
    kept = []
    in_fence = False
    for line in text.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or line.startswith("    "):
            continue
        kept.append(line)
    text = "\n".join(kept)
    text = re.sub(r"(`+).+?\1", " \u00a7 ", text, flags=re.S)  # keep a placeholder
    text = re.sub(r"</?[a-z]+>", " ", text)
    text = re.sub(r"\[[^\]]*\]\([^)]*\)", lambda m: m.group(0).split("](")[0], text)
    text = re.sub(r"<?(https?://|mailto:)\S+", " ", text)
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", " ", text)
    return text


def normal(word):
    """Lower case, without a possessive 's."""
    return re.sub(r"'s$", "", word.lower()).strip("'")


def words(text):
    return re.findall(r"[A-Za-z][A-Za-z']*[A-Za-z]|[A-Za-z]", text)


class SpellingTests(unittest.TestCase):

    def test_no_repeated_words(self):
        for name, text in documents().items():
            for match in re.finditer(r"\b(\w+)\s+\1\b", prose(text), re.I):
                if match.group(1).isdigit():
                    continue
                with self.subTest(file=name, words=match.group(0)):
                    self.fail("repeated word")

    @unittest.skipIf(SpellChecker is None, "pyspellchecker is not installed")
    def test_dictionary(self):
        checker = SpellChecker()
        allowed = {w.strip().lower() for w in read(WORDLIST).split("\n")
                   if w.strip() and not w.startswith("#")}
        for name, text in sorted(documents().items()):
            unknown = sorted({
                w for w in words(prose(text))
                if normal(w) not in allowed and checker.unknown([normal(w)])
            })
            with self.subTest(file=name):
                self.assertEqual(unknown, [], "unknown words (fix them or add to tests/wordlist.txt)")

    @unittest.skipIf(shutil.which("codespell") is None, "codespell is not installed")
    def test_codespell(self):
        for name, text in sorted(documents().items()):
            result = subprocess.run(["codespell", "-"], input=prose(text),
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    universal_newlines=True)
            with self.subTest(file=name):
                self.assertEqual(result.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
