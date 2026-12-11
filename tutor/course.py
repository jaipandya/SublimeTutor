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
        self.hint = hint      # help that doesn't give the keys away: text, or
        #                       {"osx": …, "other": …} when platforms differ

    def hint_for(self, platform):
        if isinstance(self.hint, dict):
            return self.hint.get(platform) or self.hint["other"]
        return self.hint


class Chapter:
    __slots__ = ("id", "number", "title", "summary", "intro", "skills", "minutes", "challenge")

    def __init__(self, id, number, title, summary, intro, skills, minutes, challenge="speed"):
        self.id = id
        self.number = number
        self.title = title
        self.summary = summary
        self.intro = intro
        self.skills = skills
        self.minutes = minutes
        # "tidy": tidy a messy file (chapter 1); "speed": every shortcut once,
        # against the clock
        self.challenge = challenge


LINES = Chapter(
    id="lines", number=1, title="Lines", minutes=12, challenge="tidy",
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

WORDS = Chapter(
    id="words", number=2, title="Words", minutes=12,
    summary="Delete a word or the rest of a line, change case and fix a typo in one press.",
    intro=(
        "Holding Backspace and counting characters is slow and easy to overshoot. These "
        "shortcuts work on whole words and the two ends of a line, so one press does it.",
        "Each comes with three exercises on real files, and the chapter ends with a speed "
        "round: every shortcut once, against the clock.",
    ),
    skills=[
        Skill("delete_word_back", "Delete the word before",
              "Deletes back to the start of the word before the cursor, with the space after it.",
              "Fixing the word you just typed takes one press instead of a held-down Backspace.",
              "When a word comes out wrong, delete it and type it again. It's often faster than "
              "fixing one letter.",
              "Word deleted",
              {"osx": "Delete, with the modifier that moves the cursor by word.",
               "other": "Backspace, with the modifier that moves the cursor by word."}),
        Skill("delete_word_forward", "Delete the word after",
              "Deletes forward to the end of the next word, with the space before it.",
              "Removes a word ahead of the cursor without moving there first.",
              "Use it to clear a stray word after the cursor, then keep typing where you are.",
              "Word deleted",
              {"osx": "Forward delete (Fn and Delete), with the modifier that moves by word.",
               "other": "Forward Delete, with the modifier that moves the cursor by word."}),
        Skill("delete_to_eol", "Delete to the end of the line",
              "Deletes everything from the cursor to the end of the line.",
              "Trailing comments, old values and stray text go in one press, however long.",
              "Put the cursor where the line should end, then delete the rest.",
              "Deleted to the end",
              {"osx": "It's the terminal's classic \"kill the rest of the line\" key.",
               "other": "Forward Delete, with two modifiers: one more than for a word."}),
        Skill("delete_to_bol", "Delete to the start of the line",
              "Deletes everything from the start of the line to the cursor.",
              "Pasted prompts like `$ ` and `>>> ` disappear in one press.",
              "Use it when you paste a command from a tutorial and it brings its prompt along.",
              "Deleted to the start",
              {"osx": "Delete, with Cmd: Cmd works on whole lines, Option on words.",
               "other": "Backspace, with two modifiers: one more than for a word."}),
        Skill("upper_case", "Upper case",
              "Turns the selection, or the word at the cursor, into upper case.",
              "Constants and environment variables are upper case by convention. No need to "
              "retype them.",
              "No selection needed: the cursor anywhere in the word is enough.",
              "Upper-cased", "Two steps: the K prefix, then U for upper."),
        Skill("lower_case", "Lower case",
              "Turns the selection, or the word at the cursor, into lower case.",
              "Undoes a word typed with Caps Lock on, without retyping it.",
              "Pair it with upper case: the same prefix, then L or U.",
              "Lower-cased", "Two steps: the K prefix, then L for lower."),
        Skill("transpose", "Transpose",
              "Swaps the two characters either side of the cursor.",
              "The most common typo is two letters the wrong way round. This fixes it in place.",
              "Put the cursor between the swapped letters, then press it once.",
              "Swapped", "T for transpose."),
    ],
)

TIDY = Chapter(
    id="tidy", number=3, title="Tidy code", minutes=12,
    summary="Indent, comment out, sort and wrap lines, and close HTML tags, without retyping.",
    intro=(
        "Tidying code by hand means a lot of small, careful edits: spaces at the start of each "
        "line, comment marks, reordering. These shortcuts do each of them in one press, on one "
        "line or on a whole selection.",
        "Three exercises for each, then a speed round.",
    ),
    skills=[
        Skill("indent", "Indent",
              "Moves the current line, or every selected line, one level to the right.",
              "No more adding spaces line by line. The cursor can be anywhere on the line.",
              "Select a block first to indent all of it at once.",
              "Indented", "The bracket that points right, with your main modifier."),
        Skill("unindent", "Unindent",
              "Moves the current line, or every selected line, one level to the left.",
              "Takes a line out of a block without counting spaces.",
              "Indent and unindent are a pair: the two square brackets.",
              "Unindented", "The bracket that points left, with your main modifier."),
        Skill("indent_selection", "Indent a selection with Tab",
              "With several lines selected, Tab indents them all instead of replacing them.",
              "It's the key your fingers already reach for, and it works on whole blocks.",
              "Shift and Tab does the opposite: it unindents the selection.",
              "Indented", "The key you'd press to indent one line by hand."),
        Skill("toggle_comment", "Toggle comment",
              "Comments out the current line, or every selected line, in the file's own syntax. "
              "Press it again to uncomment.",
              "Python's `#`, JavaScript's `//` and SQL's `--` all come from the one shortcut. "
              "Sublime Text knows which one the file needs.",
              "Comment out a line to try something without it, instead of deleting it.",
              "Toggled", "The key that has a slash on it, with your main modifier."),
        Skill("sort_lines", "Sort lines",
              "Sorts the selected lines, or the whole file, alphabetically.",
              "Imports, dependency lists and .gitignore files read best in order, and merge "
              "with fewer conflicts.",
              "Select just the block you want sorted; with no selection the whole file is.",
              "Sorted", "A function key, near the top left of the row."),
        Skill("wrap_lines", "Wrap lines",
              "Breaks a long line, or a paragraph, at the ruler.",
              "Long lines in comments, commit messages and Markdown become easy to read, without "
              "breaking them by hand.",
              "It keeps comment marks: a wrapped `#` comment stays a comment on every line.",
              "Wrapped", {"osx": "Q, with two modifiers: Cmd and the one for special "
                                 "characters.",
                          "other": "Q, with the modifier that opens menus."}),
        Skill("close_tag", "Close a tag",
              "Types the closing tag for the HTML element you are in.",
              "Never type a closing tag again, or get one wrong.",
              "Type the opening tag and its content, then close it with one press.",
              "Closed", {"osx": "A full stop, with Cmd and the modifier for special "
                                "characters.",
                         "other": "A full stop, with the modifier that opens menus."}),
    ],
)

CHAPTERS = [LINES, WORDS]

# The rest of the course, shown on the home screen as coming soon
UPCOMING = [
    ("Tidy code", "Indent, comment, sort and wrap."),
    ("Selections", "Lines, words, brackets and everything in between."),
    ("Multiple cursors", "Edit many places at once."),
    ("Find and replace", "Find anything, then change it everywhere."),
    ("Goto Anything", "Jump to any file, symbol or line."),
    ("Panes and tabs", "Split the screen and move between files."),
    ("Power tools", "The command palette, settings, folding and more."),
]


# Shortcuts in source/shortcuts.json that chapters still to be written will
# teach, by chapter. Empty once the course is complete.
PLANNED = {
    "Tidy code": ["indent", "unindent", "toggle_comment", "sort_lines", "wrap_lines",
                  "close_tag", "indent_selection"],
    "Selections": ["expand_to_line", "expand_to_brackets", "expand_to_scope", "expand_smart",
                   "select_all", "goto_matching_bracket", "line_start", "line_end",
                   "line_start_alt", "line_end_alt"],
    "Multiple cursors": ["find_under_expand", "quick_skip", "quick_find_all", "split_into_lines",
                         "column_select_up", "column_select_down", "soft_undo", "soft_redo"],
    "Find and replace": ["find", "find_next", "find_prev", "find_panel_next", "find_panel_prev",
                         "find_all", "use_selection_for_find", "use_selection_for_replace",
                         "incremental_find", "incremental_find_reverse",
                         "incremental_find_accept", "incremental_find_all", "replace_panel",
                         "replace_next", "replace_all", "quick_find", "quick_find_prev"],
    "Goto Anything": ["goto_anything", "goto_anything_alt", "goto_symbol", "goto_line",
                      "goto_word", "goto_symbol_in_project", "goto_definition",
                      "goto_definition_alt", "goto_reference", "goto_reference_alt",
                      "jump_back", "jump_forward"],
    "Panes and tabs": ["next_tab", "prev_tab", "close_tab", "reopen_closed_tab", "new_file",
                       "layout_two_columns", "layout_single", "focus_group_1", "focus_group_2",
                       "move_to_group_1", "move_to_group_2", "toggle_side_bar", "add_tab_right",
                       "unselect_other_tabs"],
    "Power tools": ["command_palette", "settings", "console", "toggle_spell_check",
                    "paste_from_history", "auto_complete", "fold", "unfold", "fold_all",
                    "unfold_all", "next_modification", "prev_modification",
                    "toggle_inline_diff", "revert_hunk", "find_in_files", "next_result",
                    "prev_result"],
}

# Shortcuts left out on purpose, and why
NOT_TAUGHT = {
    "cut": "everyone knows it; used in passing",
    "paste": "everyone knows it; used in passing",
    "undo": "everyone knows it; the coach shows it whenever you take a wrong turn",
    "redo": "everyone knows it",
    "sublime_tutor": "starts this tutor",
    "delete_to_eol_alt": "a second key for Delete to the end of the line, on macOS only",
    "delete_to_eol_chord": "a second key for Delete to the end of the line",
    "sort_lines_case_sensitive": "a variant of Sort lines that keeps capitals apart",
    "unindent_selection": "a variant of Indent a selection, mentioned with it",
}


def formats(skill_id):
    """The question formats a skill can be asked in.

    "predict" needs a simulator of the shortcut; every skill has the others.
    """
    from . import edits
    if skill_id in edits.OPERATIONS:
        return ("do", "keys", "action", "predict")
    return ("do", "keys", "action")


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
