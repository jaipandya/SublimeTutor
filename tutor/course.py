"""The course: chapters, and the shortcuts each one teaches.

Only words live here. Keys come from source/shortcuts.json, exercises from
tutor/drills.py and questions from tutor/questions.py. Pure Python.
"""


class Skill:
    """One shortcut as the coach talks about it."""

    __slots__ = ("id", "title", "action", "why", "habit", "done", "hint")

    def __init__(self, id, title, action, why, habit, done, hint):
        self.id = id          # its name in source/shortcuts.json and tutor/edits.py
        self.title = title    # "Duplicate a line": a heading, and a quiz answer
        self.action = action  # "Copies the line…": what it does, in one sentence
        self.why = why        # why it is worth learning
        self.habit = habit    # a good habit to keep, shown once it's done
        self.done = done      # "Duplicated": the moment it works
        self.hint = hint      # help that doesn't give the keys away


class Chapter:
    __slots__ = ("id", "number", "title", "summary", "intro", "skills", "minutes")

    def __init__(self, id, number, title, summary, intro, skills, minutes):
        self.id = id
        self.number = number
        self.title = title
        self.summary = summary
        self.intro = intro
        self.skills = skills
        self.minutes = minutes


LINES = Chapter(
    id="lines", number=1, title="Lines", minutes=12,
    summary="Add, copy, delete, move and join whole lines without selecting them first.",
    intro=(
        "Most edits touch a whole line. These seven shortcuts work on the line your "
        "cursor is on, wherever the cursor is in it, so you never have to select "
        "the line first.",
        "Each one comes with three exercises on fresh text: first with the keys "
        "shown, then with a smaller reminder, then from memory.",
    ),
    skills=[
        Skill("add_line_after", "Add a line below",
              "Opens an empty line below the current one and moves the cursor there.",
              "No more pressing End, then Return: the cursor can be anywhere on the line.",
              "Use it to start a new item in a list while you're still in the middle of "
              "the last one.",
              "Line added", "It's the key you'd press to start a new line, with one modifier."),
        Skill("add_line_before", "Add a line above",
              "Opens an empty line above the current one and moves the cursor there.",
              "The same as adding a line below, one line higher, without moving up first.",
              "Pair it with the line below shortcut: one modifier apart, they're easy to "
              "remember together.",
              "Line added", "It's the line below shortcut, plus Shift."),
        Skill("duplicate_line", "Duplicate a line",
              "Copies the current line to just below it, without touching the clipboard.",
              "Copying a line by hand takes a selection, a copy and a paste. This is one "
              "key press, and whatever is on your clipboard stays there.",
              "Duplicate, then edit the copy: the fastest way to write a line that's almost "
              "like the one above it.",
              "Duplicated", "Think D for duplicate."),
        Skill("delete_line", "Delete a line",
              "Deletes the whole current line, wherever the cursor is in it.",
              "No selecting, no Backspace held down: the line is gone in one press.",
              "Delete the line, don't empty it. An empty line left behind is one more "
              "thing to tidy up.",
              "Deleted", "Think K for kill, as in many editors."),
        Skill("swap_line_up", "Move a line up",
              "Moves the current line up by one, past the line above it.",
              "Reordering a list no longer means cut, move, paste. The line travels and "
              "the cursor travels with it.",
              "Press it again to keep going: two presses move the line up two places.",
              "Moved up", "The key is an arrow, pointing where the line should go."),
        Skill("swap_line_down", "Move a line down",
              "Moves the current line down by one, past the line below it.",
              "The mirror image of moving a line up, with the other arrow.",
              "Moving a line works with several lines too: select them first and they "
              "move together.",
              "Moved down", "The same modifiers as moving up, with the other arrow."),
        Skill("join_lines", "Join lines",
              "Joins the next line onto the end of the current one, with one space "
              "between them.",
              "Joining lines by hand means deleting a line break and the spaces after "
              "it. This does both, and leaves exactly one space.",
              "Select several lines first to join them all at once.",
              "Joined", "Think J for join."),
    ],
)

CHAPTERS = [LINES]

# The rest of the course, shown on the home screen as coming soon
UPCOMING = [
    ("Selections", "Words, lines, brackets and everything in between."),
    ("Multiple cursors", "Edit many places at once."),
    ("Find and replace", "Find anything, then change it everywhere."),
    ("Goto Anything", "Jump to any file, symbol or line."),
    ("Panes and tabs", "Split the screen and move between files."),
    ("Make it yours", "Settings, key bindings and the command palette."),
]


def chapter(chapter_id):
    for ch in CHAPTERS:
        if ch.id == chapter_id:
            return ch
    raise KeyError(chapter_id)


def skill(skill_id):
    for ch in CHAPTERS:
        for s in ch.skills:
            if s.id == skill_id:
                return s, ch
    raise KeyError(skill_id)
