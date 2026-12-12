"""The course: chapters, and the shortcuts each one teaches.

Only words live here. Keys come from source/shortcuts.json, exercises from
tutor/drills.py and questions from tutor/questions.py. Pure Python.
"""


class Skill:
    """One shortcut as the coach talks about it."""

    __slots__ = ("id", "title", "action", "why", "habit", "done", "hint", "alternates",
                 "clash", "note", "not_on")

    def __init__(self, id, title, action, why, habit, done, hint, alternates=(), clash=None,
                 note=None, not_on=None):
        self.alternates = tuple(alternates)  # other shortcuts that do the same
        # Platforms where the shortcut can't work, and why: {"osx": "…"}. The
        # coach leaves the skill out there
        self.not_on = not_on or {}
        # Other apps that often take these keys first, and what to do about it:
        # text, or {"osx": …, "other": …}
        self.clash = clash
        # Something else worth knowing on a platform: text, or {"osx": …}
        self.note = note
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

    def clash_for(self, platform):
        return _for(self.clash, platform)

    def note_for(self, platform):
        return _for(self.note, platform)


def _for(text, platform):
    """Text for a platform: text, or {"osx": …, "other": …}."""
    if isinstance(text, dict):
        return text.get(platform) or text.get("other")
    return text


# The platform the coach teaches for; None while nothing has chosen one
# (the tests, the tools), so every skill counts
_PLATFORM = [None]


def use_platform(platform):
    _PLATFORM[0] = platform


class Chapter:
    __slots__ = ("id", "number", "title", "summary", "intro", "all_skills", "minutes",
                 "challenge")

    def __init__(self, id, number, title, summary, intro, skills, minutes, challenge="speed"):
        self.id = id
        self.number = number
        self.title = title
        self.summary = summary
        self.intro = intro
        self.all_skills = skills
        self.minutes = minutes
        # "tidy": tidy a messy file (chapter 1); "speed": every shortcut once,
        # against the clock
        self.challenge = challenge

    @property
    def skills(self):
        """The skills taught on the platform in use."""
        return [s for s in self.all_skills if _PLATFORM[0] not in s.not_on]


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
               "other": "Forward Delete, with two modifiers: one more than for a word."},
              alternates=("delete_to_eol_chord", "delete_to_eol_alt")),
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
              "Your fingers already reach for Tab, and now it moves whole blocks.",
              "Shift and Tab does the opposite: it moves the selection back out.",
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
              "Imports, dependency lists and `.gitignore` files read best in order, and merge "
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

SELECTIONS = Chapter(
    id="selections", number=4, title="Selections", minutes=12,
    summary="Select a line, a string or what's inside brackets, and jump to where you need to be.",
    intro=(
        "Most edits start with a selection, and dragging the mouse to make one is slow and "
        "fiddly. These shortcuts select exactly the right piece of code, and move the cursor "
        "to the start or end of a line or to the bracket that closes a block.",
        "Three exercises for each, then a speed round.",
    ),
    skills=[
        Skill("expand_to_line", "Select a line",
              "Selects the whole line the cursor is on, newline included. Press it again to "
              "add the next line.",
              "One press, and the line is ready to cut, copy or replace.",
              "Cut a selected line and paste it somewhere else: the newline comes along, so "
              "nothing needs tidying afterwards.",
              "Selected", "L for line, with your main modifier."),
        Skill("expand_to_brackets", "Select inside brackets",
              "Selects everything between the brackets around the cursor. Press it again to "
              "include the brackets.",
              "Arguments, lists and conditions all live inside brackets: one press selects "
              "them, ready to replace.",
              "To replace all of a function's arguments, select inside the brackets and type.",
              "Selected", "M, with two modifiers: the same letter as the matching bracket."),
        Skill("expand_to_scope", "Select a whole string",
              "Selects the string the cursor is in, quotes and all.",
              "Replacing a message, a path or a URL becomes select, then type.",
              "The quotes are selected too, so type them as part of the new string.",
              "Selected", "Space, with your main modifier and Shift.",
              clash={"osx": "Launchers such as Raycast and Alfred often use these keys. If "
                     "nothing happens here, one of them has them: change its hotkey, or "
                     "press Skip.",
                     "other": "Some launchers and input methods use these keys. If nothing "
                     "happens here, another program has them: change its hotkey, or press Skip."}),
        Skill("expand_smart", "Expand the selection",
              "Grows the selection one step at a time: the word, then what's inside the "
              "brackets, then the brackets as well.",
              "One key, pressed until the selection is just right, instead of dragging the "
              "mouse.",
              "Watch the selection grow, and stop pressing when it covers what you need.",
              "Expanded", "A, with your main modifier and Shift."),
        Skill("select_all", "Select all",
              "Selects the whole file.",
              "Replace, copy or reformat a whole file in one go.",
              "Select all, then sort or indent: many commands work on the whole file at once.",
              "Selected", "A for all, with your main modifier."),
        Skill("goto_matching_bracket", "Go to the matching bracket",
              "Jumps from a bracket to the one that closes it.",
              "In a long block, find where it ends without scrolling and counting braces.",
              "Use it to check that a block closes where you think it does.",
              "Jumped", "M for matching, with Ctrl."),
        Skill("line_start", "Go to the start of the line",
              "Jumps to where the text on the line starts. Press it again for the very start.",
              "No more holding the Left arrow, or reaching for the mouse.",
              "The first press stops at the indentation, which is usually where you want to "
              "type.",
              "Jumped",
              {"osx": "The Left arrow, with your main modifier.",
               "other": "The key named after it, above the arrow keys."}),
        Skill("line_end", "Go to the end of the line",
              "Jumps to the end of the line.",
              "Add a semicolon or a comment at the end of a line without holding an arrow.",
              "Jump to the end, then add a line below: two presses, wherever you started.",
              "Jumped",
              {"osx": "The Right arrow, with your main modifier.",
               "other": "The key named after it, above the arrow keys."},
              alternates=("line_end_alt",)),
    ],
)

CURSORS = Chapter(
    id="cursors", number=5, title="Multiple cursors", minutes=15,
    summary="Edit many places at once: rename a variable, end every line, start a list.",
    intro=(
        "With several cursors, one edit happens everywhere at once. Select each place with a "
        "shortcut, then type: every cursor types the same thing.",
        "These exercises are short tasks: select with the shortcut, then type. The coach checks "
        "the result, and that the shortcut did the selecting.",
    ),
    skills=[
        Skill("find_under_expand", "Select the next occurrence",
              "Selects the word at the cursor. Each press adds the next place it occurs, with "
              "a cursor of its own.",
              "Rename a variable in a few presses, and see every change as you make it.",
              "Press it until every occurrence you want is selected, then just type.",
              "Renamed", "D, with your main modifier."),
        Skill("quick_skip", "Skip an occurrence",
              "Skips the occurrence that was just selected, and selects the next one instead.",
              "Change most occurrences and leave the rest, such as one in a comment or a "
              "message.",
              "Watch each new selection. If it's one to leave alone, skip it.",
              "Renamed", "Two steps: the K prefix, then the key that selects the next "
              "occurrence."),
        Skill("quick_find_all", "Select every occurrence",
              "Selects every occurrence of the word at the cursor, all at once.",
              "When every one should change, there's no need to press once for each.",
              "Use it when you're sure. Use next occurrence when you want to check each one.",
              "Renamed", {"osx": "G for global, with two modifiers.",
                          "other": "The find-next function key, with the modifier that "
                                   "opens menus."},
              clash={"linux": "Some Linux desktops, such as KDE and Xfce, use Alt+F3 "
                     "themselves. If nothing happens here, free it in your desktop's keyboard "
                     "settings, or press Skip."}),
        Skill("split_into_lines", "Split into lines",
              "Splits a selection of several lines into one selection per line, each with its "
              "own cursor.",
              "Edit the start or the end of many lines at once.",
              "After splitting, the Right arrow puts every cursor at the end of its line.",
              "Done", "L for lines, with your main modifier and Shift."),
        Skill("column_select_down", "Add a cursor below",
              "Adds a cursor on the line below, at the same column.",
              "Type the same thing on several lines in one go.",
              "Start at the beginning of the first line, and every line gets the same edit at "
              "its start.",
              "Done", "The Down arrow, with two modifiers.",
              clash={"windows": "On some Windows laptops, Ctrl+Alt with an arrow turns the "
                     "screen around. If it does, turn off the graphics driver's shortcut keys, or "
                     "press Skip."}),
        Skill("column_select_up", "Add a cursor above",
              "Adds a cursor on the line above, at the same column.",
              "The same as adding a cursor below, going up.",
              "Pair it with adding a cursor below: the same modifiers, the other arrow.",
              "Done", "The Up arrow, with two modifiers.",
              clash={"windows": "On some Windows laptops, Ctrl+Alt with an arrow turns the "
                     "screen around. If it does, turn off the graphics driver's shortcut keys, or "
                     "press Skip."}),
        Skill("soft_undo", "Soft undo",
              "Undoes the last change of selection, such as one occurrence too many, without "
              "undoing any edits.",
              "One press too many no longer means starting the selection again.",
              "Undo takes back edits. Soft undo takes back selections.",
              "Done", "U, with your main modifier."),
    ],
)

FIND = Chapter(
    id="find", number=6, title="Find and replace", minutes=15,
    summary="Find anything in a file, jump between matches, and change them all at once.",
    intro=(
        "Scrolling and reading to find something is slow. The Find panel finds it as you type, "
        "and a handful of shortcuts jump between matches, search for the word under the cursor "
        "or replace every match in one go.",
        "Some exercises happen in the Find panel at the bottom of the window: type into it, "
        "then press the keys the coach shows.",
    ),
    skills=[
        Skill("find", "Find",
              "Opens the Find panel. Type what you're looking for, and Return jumps to the "
              "next match.",
              "The fastest way to get anywhere in a file is to search for what's there.",
              "Escape closes the panel and leaves the match selected, ready to edit.",
              "Found", "F for find, with your main modifier."),
        Skill("use_selection_for_find", "Use the selection for find",
              "Makes the selection, or the word at the cursor, the thing to search for, "
              "without opening the panel.",
              "No typing, and no typos: search for exactly what's in front of you.",
              "Follow it with Find next to jump to where the word is used next.",
              "Searching", "E, with your main modifier."),
        Skill("find_next", "Find next",
              "Jumps to the next match of what you last searched for.",
              "Step through every match without opening the panel again.",
              "Search once, then press Find next as often as you need.",
              "Found",
              {"osx": "G, with your main modifier: G for go to the next one.",
               "other": "The function key for searching again."}),
        Skill("find_prev", "Find previous",
              "Jumps back to the previous match.",
              "Went one too far? Step back instead of starting over.",
              "Find next and Find previous are a pair: the same key, with Shift for going back.",
              "Found", {"osx": "Find next, with Shift.", "other": "Find next, with Shift."}),
        Skill("quick_find", "Quick find",
              "Jumps straight to the next place the word at the cursor is used.",
              "One press, no panel and no typing.",
              "Unlike selecting the next occurrence, it moves the selection instead of adding "
              "to it.",
              "Found", {"osx": "G, with your main modifier and the one for special characters.",
                        "other": "The function key for searching again, with Ctrl."},
              clash={"linux": "KDE uses Ctrl with a function key to switch desktops. If "
                     "nothing happens here, free it in your desktop's keyboard settings, or "
                     "press Skip."}),
        Skill("incremental_find", "Incremental find",
              "Opens a find panel that selects the match as you type. Return closes it and "
              "leaves the match selected.",
              "Find and land on something in one go, and keep typing right there.",
              "Use it to move around a file: type a few letters and press Return.",
              "Found", "I for incremental, with your main modifier."),
        Skill("find_all", "Find all",
              "In the Find panel, selects every match at once, each with its own cursor.",
              "Find every match, then edit them all together.",
              "Find all, then type: every match changes at once.",
              "Changed", "Return, with the modifier for special characters, in the Find panel."),
        Skill("replace_all", "Replace all",
              "In the Replace panel, replaces every match with what you typed.",
              "Rename something across a whole file in one go.",
              "Check the match count in the panel before replacing everything.",
              "Replaced", "Return, with two modifiers, in the Replace panel.",
              clash={"osx": "Window managers such as Rectangle, and Raycast's window commands, "
                     "often use Ctrl+Option+Return to fill the screen. If nothing happens "
                     "here, click Replace All in the panel, or press Skip."}),
    ],
)

GOTO = Chapter(
    id="goto", number=7, title="Goto Anything", minutes=15,
    summary="Open any file, jump to any function or line, and back again.",
    intro=(
        "Finding your way around a project with the mouse means scrolling and clicking "
        "through folders. Goto Anything opens any file from a few letters of its name, and "
        "its relatives jump to functions, lines, definitions and back.",
        "The tutor adds a small practice project to this window, so there are real files to "
        "jump between.",
    ),
    skills=[
        Skill("goto_anything", "Goto Anything",
              "Opens any file in the project: type a few letters of its name and press Return.",
              "The fastest way to open a file is to type its name, not to find it in folders.",
              "Type a few letters from anywhere in the name: Goto Anything matches them fuzzily.",
              "Opened", "P, with your main modifier.", alternates=("goto_anything_alt",)),
        Skill("goto_symbol", "Goto Symbol",
              "Lists the functions and classes in this file. Type part of a name to jump to it.",
              "Long files become easy to move around: jump by name, not by scrolling.",
              "In Goto Anything, typing @ does the same.",
              "Jumped", "R, with your main modifier."),
        Skill("goto_line", "Goto Line",
              "Jumps to a line number.",
              "Error messages and stack traces give a line number: go straight there.",
              "In Goto Anything, typing : and a number does the same.",
              "Jumped", "G, with Ctrl."),
        Skill("jump_back", "Jump back",
              "Goes back to where the cursor was before a jump.",
              "Look something up, then return to where you were working, in one press.",
              "Jump to a definition to read it, then jump back to carry on.",
              "Back", "The minus key, with one modifier."),
        Skill("jump_forward", "Jump forward",
              "Goes forward again, after jumping back.",
              "Move through your jump history in both directions, like a browser's back and "
              "forward.",
              "Jump back and jump forward are a pair: the same key, with Shift for forward.",
              "Forward", "Jump back, with Shift."),
        Skill("goto_symbol_in_project", "Goto Symbol in Project",
              "Lists the functions and classes in every file of the project. Type part of a "
              "name to jump to it.",
              "Find a function without knowing which file it's in.",
              "Use it when you know the name but not the file.",
              "Jumped", "Goto Symbol, with Shift."),
        Skill("goto_definition", "Goto Definition",
              "Jumps to where the function under the cursor is defined, in any file.",
              "Read what a function does without searching for it.",
              "Goto Definition, read, then jump back to where you were.",
              "Jumped", "A function key near the right end of the row.",
              alternates=("goto_definition_alt",)),
        Skill("goto_reference", "Goto Reference",
              "Jumps to where the function under the cursor is used.",
              "See how a function is called before you change it.",
              "Goto Definition and Goto Reference are a pair: the same key, with Shift for "
              "the uses.",
              "Jumped", "Goto Definition, with Shift.", alternates=("goto_reference_alt",)),
    ],
)

PANES = Chapter(
    id="panes", number=8, title="Panes and tabs", minutes=15,
    summary="Switch, close and reopen tabs, split the window into columns, and move between "
            "them.",
    intro=(
        "With several files open, getting around tabs and columns by keyboard keeps your "
        "hands where they work. These shortcuts change the tutor window itself: it puts "
        "itself back after each exercise.",
        "The tabs are files from the practice project.",
    ),
    skills=[
        Skill("next_tab", "Next tab", "Switches to the tab to the right.",
              "Move between open files without reaching for the mouse.",
              "Keep the files you're working on next to each other, then flip between them.",
              "Switched", {"osx": "The Right arrow, with Cmd and the modifier for special "
                                  "characters.",
                           "other": "Page Down, with Ctrl."}),
        Skill("prev_tab", "Previous tab", "Switches to the tab to the left.",
              "The same as Next tab, going the other way.",
              "Next and previous tab are a pair: the same modifiers, the other direction.",
              "Switched", {"osx": "The Left arrow, with Cmd and the modifier for special "
                                  "characters.",
                           "other": "Page Up, with Ctrl."}),
        Skill("close_tab", "Close a tab", "Closes the tab in front.",
              "Tidy up open files as you finish with them.",
              "Closed something by mistake? Reopen closed tab brings it back.",
              "Closed", "W, with your main modifier."),
        Skill("reopen_closed_tab", "Reopen a closed tab",
              "Opens the file you closed last, again.",
              "A tab closed by mistake is one press away.",
              "Press it again to reopen the one you closed before that.",
              "Reopened", "T, with your main modifier and Shift."),
        Skill("new_file", "New file", "Opens a new, empty file.",
              "Somewhere to paste or write something down, instantly.",
              "Give it a syntax from the command palette to get highlighting and comments.",
              "Opened", "N for new, with your main modifier."),
        Skill("layout_two_columns", "Two columns",
              "Splits the window into two columns.",
              "See two files side by side: code and its tests, or a function and where it's "
              "used.",
              "Move a file into the second column once it's split.",
              "Split", {"osx": "2, with Cmd and the modifier for special characters.",
                        "other": "2, with the modifier that opens menus and Shift."}),
        Skill("layout_single", "One column",
              "Puts the window back into a single column.",
              "Back to one file at a time when you're done comparing.",
              "Single and two columns are a pair: 1 and 2, with the same modifiers.",
              "Merged", {"osx": "1, with Cmd and the modifier for special characters.",
                         "other": "1, with the modifier that opens menus and Shift."}),
        Skill("focus_group_1", "Go to the first column",
              "Moves the keyboard to the first column.",
              "Switch between side-by-side files without the mouse.",
              "The number is the column: 1 for the first, 2 for the second.",
              "Moved", "1, with Ctrl.",
              clash={"osx": "macOS uses Ctrl with a number to switch between desktops, if you "
                     "have several. If nothing happens here, turn that off in System Settings, "
                     "Keyboard, Keyboard Shortcuts, Mission Control, or press Skip."}),
        Skill("focus_group_2", "Go to the second column",
              "Moves the keyboard to the second column.",
              "The same as going to the first column, one column along.",
              "Pair it with moving a file there to set up a side-by-side view.",
              "Moved", "2, with Ctrl.",
              clash={"osx": "macOS uses Ctrl with a number to switch between desktops, if you "
                     "have several. If nothing happens here, turn that off in System Settings, "
                     "Keyboard, Keyboard Shortcuts, Mission Control, or press Skip."}),
        Skill("move_to_group_1", "Move a file to the first column",
              "Moves the tab in front into the first column.",
              "Rearrange side-by-side files without dragging tabs.",
              "The number is where the file goes: 1 for the first column.",
              "Moved", "1, with Ctrl and Shift."),
        Skill("move_to_group_2", "Move a file to the second column",
              "Moves the tab in front into the second column.",
              "Put the file you're reading next to the one you're editing.",
              "Split into two columns, then move a file across: a side-by-side view in two "
              "presses.",
              "Moved", "2, with Ctrl and Shift."),
        Skill("toggle_side_bar", "Show or hide the side bar",
              "Shows the side bar with the project's files, or hides it.",
              "More room for code when you don't need the file list.",
              "Hide it while you write, and use Goto Anything to open files.",
              "Toggled", "Two steps: the K prefix, then B for bar."),
        Skill("add_tab_right", "Select the next tab too",
              "Adds the tab to the right to the selected tabs, to show them side by side.",
              "Compare two files without changing the layout.",
              "Select several tabs, and Sublime Text shows them all at once.",
              "Selected", "Two steps: the J prefix, then the Right arrow with Shift."),
        Skill("unselect_other_tabs", "Back to one tab",
              "Leaves only the tab in front selected.",
              "Back to a single file after comparing.",
              "Select the next tab, compare, then come back to one with this.",
              "Done", "Two steps: the J prefix, then the Up arrow."),
    ],
)

FOLDING = Chapter(
    id="folding", number=9, title="Folding and changes", minutes=12,
    summary="Fold code out of the way, and find, see and undo what you changed.",
    intro=(
        "Long files are easier to read with the parts you're not working on folded away. And "
        "Sublime Text marks every line you've changed since the file was saved: these "
        "shortcuts jump between those changes, show them and take them back.",
        "Three exercises for each, then a speed round.",
    ),
    skills=[
        Skill("fold", "Fold", "Folds the block the cursor is in, so only its first line shows.",
              "Hide the code you're not reading, and see more of what you are.",
              "Fold the functions you're done with, and the file gets shorter as you go.",
              "Folded", "The left square bracket, with two modifiers."),
        Skill("unfold", "Unfold", "Unfolds the folded block at the cursor.",
              "Bring back what you folded, exactly where it was.",
              "Fold and unfold are a pair: the two square brackets.",
              "Unfolded", "The right square bracket, with two modifiers."),
        Skill("fold_all", "Fold everything",
              "Folds every top-level block, so you see just the names of the functions.",
              "An outline of the whole file, in one press.",
              "Fold everything, find the function you want, then unfold just that one.",
              "Folded", "Two steps: the K prefix, then 1 for the first level.",
              not_on={"osx": "the menu takes the second step, Cmd+1, first and goes to the "
                             "first tab; the command palette's Code Folding: Fold All works"}),
        Skill("unfold_all", "Unfold everything", "Unfolds everything in the file.",
              "Back to the whole file after reading an outline.",
              "Fold what you're not reading as you go, then bring it all back in one press.",
              "Unfolded", "Two steps: the K prefix, then J.",
              note={"osx": "To fold everything on a Mac, run Code Folding: Fold All from the "
                     "command palette. Its shortcut, Cmd+K, Cmd+1, doesn't reach Sublime Text: "
                     "the menu takes Cmd+1 and goes to your first tab."}),
        Skill("next_modification", "Next change",
              "Jumps to the next line you changed since the file was saved.",
              "Review your own changes before you commit, without hunting for them.",
              "Step through every change with it before you save and commit.",
              "Jumped", "The full stop, with Ctrl."),
        Skill("prev_modification", "Previous change", "Jumps to the previous changed line.",
              "The same as next change, going back up.",
              "Next and previous change are a pair: the full stop and the comma.",
              "Jumped", "The comma, with Ctrl."),
        Skill("toggle_inline_diff", "Show a change inline",
              "Shows what the changed lines at the cursor were before, right in the file.",
              "See exactly what you changed, without a separate diff tool.",
              "Press it again to hide the old lines.",
              "Shown", "Two steps: the K prefix, then the slash key."),
        Skill("revert_hunk", "Revert a change",
              "Puts the changed lines at the cursor back the way they were when saved.",
              "Undo one change without undoing everything you did after it.",
              "Show the change inline first if you want to check what you're reverting.",
              "Reverted", "Two steps: the K prefix, then Z, as in undo."),
    ],
)

POWER = Chapter(
    id="power", number=10, title="Power tools", minutes=15,
    summary="The command palette, the console, spell check, paste history, completions and "
            "searching every file.",
    intro=(
        "The last chapter gathers the tools that make everything else faster: a palette that "
        "runs any command by name, a history of everything you copied, completions as you "
        "type, and search across every file in a project.",
        "Three exercises for each, then a final speed round.",
    ),
    skills=[
        Skill("command_palette", "Command palette",
              "Runs any command by typing part of its name.",
              "You don't need to remember every shortcut: type what you want to do.",
              "The palette shows each command's shortcut too. Use it to learn new ones.",
              "Done", "P, with your main modifier and Shift."),
        Skill("console", "Console", "Opens the console, where Sublime Text and packages log "
              "what they do.",
              "When something doesn't work, the reason is usually in the console.",
              "Press it again to close the console.",
              "Opened", "The backquote key, with Ctrl."),
        Skill("toggle_spell_check", "Spell check",
              "Turns spell checking on or off for the file.",
              "Catch typos in comments, documentation and commit messages.",
              "Turn it on for prose, and off again for code full of names.",
              "Toggled", "A function key, about halfway along the top row."),
        Skill("auto_complete", "Show completions",
              "Shows the words and snippets that can complete what you're typing.",
              "Long names are typed once: after that, three letters and Return.",
              "Completions come from the words already in your files.",
              "Completed", "Space, with Ctrl.",
              clash={"osx": "macOS uses these keys to switch input sources. If nothing happens "
                   "here, turn that off in System Settings, Keyboard, Keyboard Shortcuts, "
                   "Input Sources, or press Skip.",
                   "other": "Input methods for some languages use these keys. If nothing "
                   "happens here, another program has them: change its hotkey, or press "
                   "Skip."}),
        Skill("paste_from_history", "Paste from history",
              "Shows what you copied recently, to paste any of it.",
              "Copy several things, then paste each where it goes.",
              "Copy freely: nothing is lost when you copy something new.",
              "Pasted", "Two steps: the K prefix, then V, as in paste.",
              note="The list keeps the keyboard until you choose: pick with the arrow keys and "
                   "Return, or press Escape to close it without pasting."),
        Skill("find_in_files", "Find in Files",
              "Searches every file in the project, and lists the matches.",
              "Find everywhere a function, a setting or a message is used.",
              "Press Return on a result to open that file at that line.",
              "Searched", "F, with your main modifier and Shift."),
        Skill("next_result", "Next result",
              "Opens the next match from a Find in Files search.",
              "Go through every match without clicking each one.",
              "Search once, then step through the results with it.",
              "Opened", "A function key, just left of the middle of the top row."),
        Skill("prev_result", "Previous result",
              "Opens the previous match from a Find in Files search.",
              "The same as next result, going back.",
              "Next and previous result are a pair: F4, and F4 with Shift.",
              "Opened", "Next result, with Shift."),
    ],
)

CHAPTERS = [LINES, WORDS, TIDY, SELECTIONS, CURSORS, FIND, GOTO, PANES, FOLDING, POWER]

# The rest of the course, shown on the home screen as coming soon
UPCOMING = [
]


# Shortcuts in source/shortcuts.json that chapters still to be written will
# teach, by chapter. Empty once the course is complete.
PLANNED = {
}

# Shortcuts left out on purpose, and why
NOT_TAUGHT = {
    "cut": "everyone knows it; used in passing",
    "paste": "everyone knows it; used in passing",
    "undo": "everyone knows it; the coach shows it whenever you take a wrong turn",
    "redo": "everyone knows it",
    "sublime_tutor": "starts this tutor",
    "sort_lines_case_sensitive": "a variant of Sort lines that keeps capitals apart",
    "soft_redo": "the reverse of Soft undo, mentioned with it",
    "find_panel_next": "Return in the Find panel, used in the Find exercises",
    "find_panel_prev": "Shift and Return in the Find panel, the reverse of Return",
    "incremental_find_accept": "Return in the incremental find panel, used in its exercises",
    "incremental_find_all": "Find all in the incremental find panel, as in the Find panel",
    "incremental_find_reverse": "Incremental find going up, mentioned with it",
    "replace_panel": "opens the Replace panel, used in the Replace all exercises",
    "replace_next": "replaces one match at a time, mentioned with Replace all",
    "use_selection_for_replace": "the Replace panel's version of Use the selection for find",
    "quick_find_prev": "the reverse of Quick find",
    "goto_word": "on Windows and Linux only; Goto Anything with # does the same everywhere",
    "line_start_alt": "on macOS, Ctrl+A goes to the very first column, not to where the text "
                      "starts: the chapter teaches Cmd+Left",
    "settings": "on macOS only; the command palette's Preferences: Settings works everywhere",
    "unindent_selection": "a variant of Indent a selection, mentioned with it",
}


def formats(skill_id):
    """The question formats a skill can be asked in.

    "predict" needs a simulator of the shortcut; every skill has the others.
    """
    from . import edits
    if skill_id in edits.OPERATIONS and edits.kind(skill_id) == "edit":
        return ("do", "keys", "action", "predict")
    return ("do", "keys", "action")


def chapter(chapter_id):
    for ch in CHAPTERS:
        if ch.id == chapter_id:
            return ch
    raise KeyError(chapter_id)


def skill(skill_id):
    for ch in CHAPTERS:
        for s in ch.all_skills:
            if s.id == skill_id:
                return s, ch
    raise KeyError(skill_id)
