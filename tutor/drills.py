"""Practice exercises, generated fresh every time.

Each exercise is a small piece of text with one line to work on (outlined in
the practice file), a task in plain words, and the text you should end up
with, worked out by tutor/edits.py. The same seed always makes the same
exercise, so a test can check thousands of them. Pure Python.
"""
import random

from . import edits

# Things in an order everyone knows, for "put the line back in order".
ORDERED = [
    ["Preheat the oven", "Mix the flour and sugar", "Beat in the eggs",
     "Pour into the tin", "Bake for 30 minutes", "Let it cool"],
    ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"],
    ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    ["January", "February", "March", "April", "May", "June", "July", "August"],
    ["git switch -c fix-typo", "git add README.md", "git commit -m 'Fix a typo'",
     "git push -u origin fix-typo", "Open a pull request"],
    ["Write a failing test", "Make it pass", "Clean up the code", "Commit"],
    ["Boil the water", "Warm the pot", "Add the tea", "Pour the water", "Wait three minutes",
     "Pour a cup"],
    ["Step 1: unpack the box", "Step 2: plug it in", "Step 3: turn it on",
     "Step 4: pick a language", "Step 5: connect to Wi-Fi", "Step 6: enjoy"],
    ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"],
    ["<html>", "<head>", "<title>Notes</title>", "</head>", "<body>", "</body>", "</html>"],
    ["Spring", "Summer", "Autumn", "Winter"],
    ["XS", "S", "M", "L", "XL", "XXL"],
    ["do", "re", "mi", "fa", "sol", "la", "ti"],
    ["Plan the trip", "Book the flights", "Pack the bags", "Fly out", "Explore",
     "Fly home", "Share the photos"],
    ["Clone the repository", "Install the dependencies", "Run the tests", "Fix the bug",
     "Run the tests again", "Open a pull request"],
    ["Alpha", "Beta", "Release candidate", "Stable release"],
    ["Ready", "Set", "Go"],
    ["Chapter 1: The beginning", "Chapter 2: The journey", "Chapter 3: The storm",
     "Chapter 4: The return", "Chapter 5: The end"],
]

# Short lists to add to, copy from and tidy.
LISTS = [
    ["apples", "bread", "milk", "eggs", "coffee", "rice", "tomatoes", "cheese"],
    ["passport", "phone charger", "toothbrush", "sunglasses", "a good book", "headphones"],
    ["color: #333;", "margin: 0 auto;", "padding: 1rem;", "font-size: 16px;",
     "line-height: 1.5;", "border-radius: 4px;"],
    ["import os", "import sys", "import json", "import time", "import random"],
    ["name = 'Sublime Tutor'", "version = 3", "debug = False", "theme = 'dark'",
     "tab_size = 4", "word_wrap = True"],
    ["Reply to the email from the bank", "Water the plants", "Book a dentist appointment",
     "Pay the electricity bill", "Call the plumber", "Renew the library books"],
    ["red", "orange", "yellow", "green", "blue", "indigo", "violet"],
    ["- [ ] Write the outline", "- [ ] Find three sources", "- [ ] Draft the intro",
     "- [ ] Ask for feedback", "- [ ] Proofread"],
    ["const width = 800;", "const height = 600;", "const margin = 20;", "const color = 'teal';",
     "const speed = 2;", "const lives = 3;"],
    ["guitar", "piano", "violin", "drums", "trumpet", "cello", "flute", "harp"],
    ["SELECT name", "FROM users", "WHERE active = 1", "ORDER BY name", "LIMIT 10"],
    ["Paris", "Lisbon", "Kyoto", "Nairobi", "Lima", "Oslo", "Hanoi", "Toronto"],
    ["<li>Home</li>", "<li>About</li>", "<li>Blog</li>", "<li>Projects</li>", "<li>Contact</li>"],
    ["oats", "honey", "blueberries", "yogurt", "almonds", "banana", "cinnamon"],
    ["git status", "git diff", "git log --oneline", "git stash", "git pull --rebase"],
    ["Sleep eight hours", "Drink more water", "Walk after lunch", "Read before bed",
     "Stretch in the morning"],
]

# Sentences broken in two, for Join Lines.
SENTENCES = [
    ("The quick brown fox", "jumps over the lazy dog."),
    ("Practice does not make perfect;", "perfect practice makes perfect."),
    ("Every shortcut you learn", "saves a second a hundred times a day."),
    ("A journey of a thousand miles", "begins with a single step."),
    ("Simple is better", "than complex."),
    ("The best way to learn a tool", "is to use it."),
    ("Measure twice,", "cut once."),
    ("Keep your hands on the keyboard", "and your eyes on the code."),
    ("Small steps every day", "add up to big changes."),
    ("Code is read much more often", "than it is written."),
    ("Make it work,", "then make it right."),
    ("You can join these two lines", "with one key press."),
]


class Drill:
    """One exercise: start here, end there, with this many presses."""

    __slots__ = ("skill", "start", "expected", "marks", "task", "note", "times")

    def __init__(self, skill, start, expected, marks, task, note, times=1):
        self.skill = skill
        self.start = start
        self.expected = expected
        self.marks = marks
        self.task = task
        self.note = note
        self.times = times

    def solved_by(self, buffer):
        return buffer.same_text(self.expected)


def _pick(rng, pool, lo, hi):
    """A run of lo..hi items, in their order, from one list of the pool."""
    items = rng.choice(pool)
    n = rng.randint(min(lo, len(items)), min(hi, len(items)))
    first = rng.randint(0, len(items) - n)
    return list(items[first:first + n])


def _mix(rng, lo, hi):
    """lo..hi different items from one list, in any order: lists to add to and tidy."""
    items = rng.choice(LISTS)
    n = rng.randint(min(lo, len(items)), min(hi, len(items)))
    return rng.sample(items, n)


def _cursor(rng, line):
    return rng.randint(0, len(line))


def _make(skill, rng, lines, row, task, note, times=1, marks=None):
    start = edits.Buffer(lines, row, _cursor(rng, lines[row]))
    expected = edits.apply(skill, start, times)
    return Drill(skill, start, expected, marks if marks is not None else [row], task, note, times)


def add_line_after(rng, level):
    lines = _mix(rng, 4 + level, 6 + level)
    row = rng.randint(0, len(lines) - 2)
    return _make("add_line_after", rng, lines, row,
                 "Add an empty line below the outlined line.",
                 "add a line below this one")


def add_line_before(rng, level):
    lines = _mix(rng, 4 + level, 6 + level)
    # Not the last line: there, moving the line down looks just the same
    row = rng.randint(1, len(lines) - 2)
    return _make("add_line_before", rng, lines, row,
                 "Add an empty line above the outlined line.",
                 "add a line above this one")


def duplicate_line(rng, level):
    lines = _mix(rng, 4 + level, 6 + level)
    row = rng.randint(0, len(lines) - 1)
    return _make("duplicate_line", rng, lines, row,
                 "Make a copy of the outlined line, right below it.",
                 "copy this line")


def delete_line(rng, level):
    lines = _mix(rng, 4 + level, 6 + level)
    # A line that appears twice: delete the repeat
    row = rng.randint(1, len(lines) - 1)
    source = rng.randint(0, row - 1)
    lines.insert(row, lines[source])
    return _make("delete_line", rng, lines, row,
                 "This line is a repeat. Delete it.",
                 "delete this line")


def _misplace(rng, level, up):
    """An ordered list with one line moved out of place by 1 or 2."""
    lines = _pick(rng, ORDERED, 5 + level, 6 + level)
    distance = 2 if level >= 2 and len(lines) >= 5 else 1
    if up:
        # The line sits too low: it must move up
        home = rng.randint(0, len(lines) - 1 - distance)
        row = home + distance
    else:
        home = rng.randint(distance, len(lines) - 1)
        row = home - distance
    item = lines.pop(home)
    lines.insert(row, item)
    return lines, row, distance


def swap_line_up(rng, level):
    lines, row, distance = _misplace(rng, level, up=True)
    where = "one line" if distance == 1 else "two lines"
    return _make("swap_line_up", rng, lines, row,
                 "The outlined line is too low. Move it up %s to put the list in order." % where,
                 "move this line up", times=distance)


def swap_line_down(rng, level):
    lines, row, distance = _misplace(rng, level, up=False)
    where = "one line" if distance == 1 else "two lines"
    return _make("swap_line_down", rng, lines, row,
                 "The outlined line is too high. Move it down %s to put the list in order."
                 % where,
                 "move this line down", times=distance)


def join_lines(rng, level):
    head, tail = rng.choice(SENTENCES)
    around = _pick(rng, LISTS, 1 + level, 2 + level)
    split = rng.randint(0, len(around))
    lines = around[:split] + [head, tail] + around[split:]
    row = split
    return _make("join_lines", rng, lines, row,
                 "This sentence is broken across two lines. Join them into one.",
                 "join this line with the next", marks=[row, row + 1])


GENERATORS = {
    "add_line_after": add_line_after,
    "add_line_before": add_line_before,
    "duplicate_line": duplicate_line,
    "delete_line": delete_line,
    "swap_line_up": swap_line_up,
    "swap_line_down": swap_line_down,
    "join_lines": join_lines,
}


def generate(skill, seed, level=0):
    """A fresh exercise for a skill. level 0..2 makes it a little longer."""
    return GENERATORS[skill](random.Random(seed), level)


def wrong_turn(drill, buffer, skills):
    """If the buffer is what another shortcut would have made, name it.

    Lets the coach say "that was Duplicate Line" instead of just "not quite".
    """
    for other in skills:
        if other == drill.skill:
            continue
        if buffer.same_text(edits.apply(other, drill.start)):
            return other
    return None
