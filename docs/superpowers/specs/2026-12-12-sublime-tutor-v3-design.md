# Sublime Tutor 3: an interactive coach

Status: building chapter 1 on the `v3` branch, for the owner's feedback before
the other chapters are written.

## Why

Sublime Tutor 2 teaches with static Markdown lessons. You read an exercise,
do it, and nothing checks whether you did it, or whether you still remember
the shortcut a week later. Version 3 watches what you do inside Sublime Text,
reacts to it, and keeps bringing shortcuts back with spaced repetition until
they stick, the way Rex Tutor does for the Rex terminal.

The owner's priorities, in their words: "the best UX", "user friendly",
"follow the best practices", "many many quiz questions, cementing the
understanding of user for every topic, and giving them enough chances to
practice each shortcut", and "write tests so that nothing goes broken".

## Goals

- A coach panel beside a practice file: it says what to try, notices when
  you have done it, explains what happened and moves on.
- Deliberate practice: every shortcut is learnt once with its keys shown,
  then recalled from memory after another shortcut, never three times in a
  row (changed 2026-12-12, at the owner's request: repeats in a row let the
  learner press without thinking).
- Generated exercises and questions, so practice never runs out: fresh text
  for every exercise, and questions built from the verified shortcut table.
- Real spaced repetition (Leitner boxes, as in Rex Tutor): what you miss
  comes back first; what you know comes back less and less often.
- Correct by construction: every exercise is checked against what Sublime
  Text really does, on every platform's shortcuts.

## Non-goals (for now)

- AI-written exercises. Possibly an optional extra later.
- Sublime Text 3 and early Sublime Text 4 builds. Version 3 needs build 4213
  or later. Older builds keep getting 2.0.1 from Package Control.

## Anti-goals

- Teaching a wrong shortcut, ever.
- Getting in the way of the user's own work: no global key bindings, no work
  on every keystroke outside the tutor, nothing slow on the main thread.
- A coach that nags: no timers that fail you, no lost progress.

## Decisions

- **Generated, not AI-written** (owner's pick): exercises and questions come
  from `source/shortcuts.json`, which the tests check against Sublime Text's
  own keymaps.
- **Latest Sublime Text only** (owner's call): build 4213 or later.
- **One branch, chapter 1 first** (owner's call), then feedback.
- Everything else below is the builder's call.

## How it works

### Layout

`Sublime Tutor: Start` opens a new window with two columns:

- **Practice** (left, about 60%): a scratch file holding the exercise text.
  The lines to work on are outlined, with a short note at the right edge
  ("← duplicate this line"). It is a normal editor: every shortcut works.
- **Coach** (right): an HTML tab showing where you are, what to do, the
  shortcut as keycaps for your platform, a hint, and feedback. Links in it
  (Hint, Reset, Skip, Next, answers) are clickable; the same actions are in
  the command palette.

The coach uses the colour scheme's own colours (`var(--greenish)` and so
on), so it fits light and dark schemes.

### A chapter

1. **Warm-up**: up to three questions due for review from earlier chapters.
2. **Steps**: learn and recall, interleaved: learn A, learn B, recall A,
   learn C, recall B ... (Coach.plan_for). Learning shows the keys, then
   why it's worth it and a habit. A recall hides the keys, with a memory
   hook and "show the keys" one click away; a recall that needed the keys
   or took a wrong turn comes back two exercises later (up to twice more),
   until it's done unaided. Each exercise passes when the text is right and
   the taught command ran.
   If the text is right but the command didn't run (edited by hand), the
   coach says so and offers to reset.
3. **Quiz**: generated questions covering every shortcut in the chapter at
   least twice, interleaved, in four formats:
   - *Show me*: do it on fresh text, with no keys shown.
   - *Which keys*: pick the shortcut for an action, out of four.
   - *What does it do*: pick the action for a shortcut, out of four.
   - *Predict*: pick the text you would get after a shortcut, out of four.
   Choice questions open a quick panel (arrows and Enter) and can also be
   clicked in the coach.
4. **Challenge**: turn a block of text into a target using the chapter's
   shortcuts.
5. **Summary**: score, what moved up or down, and when it comes back.

The home screen lists chapters, "Review (N due)" and "Practice" (endless
drills of the shortcuts you have learned, weakest first).

### Noticing what you do

- `on_post_text_command` reports every command (name and args), whatever ran
  it, for views marked as practice views.
- Text and selections are checked after each change.
- **Key observer** (unproven until a real key press confirms it): the
  package ships per-platform keymaps whose bindings only observe. Each has a
  `setting.sublime_tutor_practice` context first, so nothing runs outside
  the practice file, then a custom `sublime_tutor.pressed` context whose
  query records the key and answers false, so Sublime Text falls through to
  its own binding. That tells "pressed the shortcut" apart from "used the
  menu". Until it is proven, it only adds a "with the keyboard" badge; no
  step depends on it.

### Spaced repetition

Items are (shortcut, format) pairs; each review generates a fresh instance.
Leitner boxes 1–5, as in Rex Tutor: right moves up a box, wrong goes back to
box 1, and a confident wrong answer is reviewed first. An item is due when
enough chapters (1, 2, 4, 8) or days (1, 3, 7, 14) have passed for its box.

### Code layout

- `sublime_tutor.py`: the only plugin file. Commands and event listeners,
  kept thin. Purges the package's submodules on reload.
- `tutor/` (pure Python, no `sublime` import, tested in CI):
  - `keys.py`: shortcut formatting per platform.
  - `edits.py`: simulators of the taught commands on text and selections.
  - `drills.py`: exercise generators (seeded), built on `edits.py`.
  - `questions.py`: question generators with plausible wrong answers.
  - `leitner.py`: the review schedule.
  - `course.py`: chapters and their steps (words: why, habit, hints).
  - `flow.py`: the chapter state machine. Returns effects, never calls
    Sublime Text.
  - `render.py`: the coach's HTML.
  - `store.py`: progress, loaded defensively and saved atomically.
- `tutor/driver.py`: the only module besides the plugin that imports
  `sublime`; it performs the flow's effects.
- Progress lives in `Packages/User/Sublime Tutor/progress.json`; settings in
  `Sublime Tutor.sublime-settings` with a Package Settings menu entry.

### Tests

- Unit tests for every pure module, run in CI on Linux and macOS.
- Generator properties over many seeds: every exercise is solvable with its
  shortcut, starts unsolved, and has exactly one right choice per platform.
- A whole chapter played through `flow.py` with simulated commands.
- Resource checks: menus, palette, settings, and that every shipped key
  binding carries the practice-file context.
- Spelling of every word the coach shows.
- A live test (local, not CI): a dev-only command runs every generator's
  exercise through the real Sublime Text command and compares the result
  with the simulator; with the Accessibility permission, a second test
  presses real keys and checks that the coach advances.

## Release

Nothing from `v3` is tagged or merged while Package Control PR #9708 is
open: tags are global, and the channel serves any tag to Sublime Text 4.
When 3.0 is ready, the channel entry changes to serve 2.x to builds
4000–4212 and 3.x to 4213 and later.

## Status

All ten chapters are built: 82 shortcuts. Every other shortcut in
`source/shortcuts.json` is listed in `course.NOT_TAUGHT` with the reason.
The 2.0 Markdown lessons stay in `tutorial/` as a reference to read; the
coach doesn't open them.

## What we learned building it

Checked in Sublime Text 4 build 4215 on macOS. Keep these in mind; each one
cost several tries to find.

### Key observer

- A key binding whose context asks the plugin and gets False falls through to
  Sublime Text's own binding: proven with real key presses (Cmd+Shift+J).
- A `setting.*` context listed first is checked natively: in any other file
  the plugin is never called, so the observer costs nothing elsewhere.

- On macOS, a shortcut that is also a menu item's key equivalent (Close Tag,
  Cmd+Option+.) goes to the menu before any key binding: the observer is
  never asked, and the command arrives with an `event` argument. A click on
  the menu looks the same, so "with the keyboard" is unknown there, not no.
- Two-key chords (Cmd+K, Cmd+U) consult the observer on both presses.

### Editor behaviour worth knowing

- Wrap Lines (built into the C++ core; `paragraph.py` holds the old
  version): the first line may reach the ruler, later lines stop one column
  short, and the paragraph's final newline counts towards its last line.
  Measured on 159 real wraps.
- Delete Word treats `_` as part of a word and takes spaces before the
  cursor along with the word before them.
- Toggle Comment puts Python's `# ` at the indentation; other languages at
  column 0; CSS wraps in `/*…*/`; plain text has no comments.
- An exercise that another shortcut would also solve is never generated:
  `drills.generate` rejects it.

### minihtml (the coach panel)

- `font-family: system` for UI text; the default is the editor font.
- Margins on inline elements are ignored. Inline-block elements always touch
  their neighbours: no margin, padding, spacer or space separates them.
  Keycaps are therefore plain inline elements separated by `&nbsp;`, inside a
  container whose line height fits them (their padding is drawn but takes no
  layout space).
- An empty inline-block renders only if its line has some text; a row of
  pills needs a trailing `&nbsp;`.
- `.a .b` and `.a.b` work; `.a.b .c` is ignored (a test checks for it).
- A block inside a link does not render; links wrap inline content only.
- `html.escape(quote=True)` writes `&#x27;`, which minihtml may not decode:
  text is escaped without quotes.
- `add_regions` wants one annotation per region (pad with empty strings), or
  it raises.

### Focus

- Sublime Text runs no key bindings while an HTML sheet has focus, and
  reports no focus change when one takes it. The driver checks four times a
  second and hands the keyboard back to the practice file.
- The coach sheet is found by the id stored in the window's settings, not
  "the first HTML sheet".
- Sublime Text only reloads `sublime_tutor.py`; it purges `tutor.*` modules
  so a reload picks up every change, and re-adopts open tutor windows.

### Testing

- `tools/live_test.py` drives the real editor: it checks every generated
  exercise against the real command in its file's syntax, then plays a
  chapter with real key presses (macOS, Accessibility permission).
- Keys go to the frontmost Sublime Text window, so the test brings the tutor
  window to the front before each press.

### Later chapters

- Opening the command palette or Goto Anything runs no command a plugin
  hears about. Its input field becoming active does: `on_activated` with
  `view.element()` of `command_palette:input` or `goto_anything:input`.
- On macOS, Cmd+1 to 9 pick a tab (`select_by_index`); Ctrl+1 to 4 focus a
  group.
- Expand Selection to brackets selects the innermost pair around the
  cursor, so an exercise never puts the cursor inside an inner pair.
- Fold by level may fold more than the top-level blocks: the check counts
  at least as many folds as functions.
- Paste from history reads `Default.paste_from_history.g_clipboard_history`,
  which an exercise can fill. `set_reference_document` gives a file a saved
  version, so the diff markers, Next change and Revert work on it.
- Launchers such as Raycast and Alfred often take Cmd+Shift+Space, and macOS
  input sources take Ctrl+Space: the keys never reach Sublime Text. Those
  steps say so (`Skill.clash`), and the live test runs those commands
  instead of pressing the keys.

### Reloads and restarts

- After a plugin reload, the old session's timers keep running, from the
  old code. Each session stamps the window with its own token and stops
  when the window has a newer one; without that, an old session drew its
  old screen over the new one four times a second.
- After a restart, Sublime Text restores the practice file but not the
  coach: HTML sheets aren't saved. Adopting a window makes a new coach, and
  keeps only one.

### Live testing

- A two-step shortcut is cancelled by any command run between its keys,
  including the one that brings the tutor window to the front.
- The live test takes over the keyboard and brings Sublime Text to the front
  for every key press: nobody can use the Mac while it runs.
- Type one letter at a time, after a pause for the panel to open: a whole
  word at once outruns the Find panel's search as you type, and letters go
  missing or land in the file.
- Jump back and Jump forward use a history per window, kept by
  Default/history_list.py: the coach clears the tutor window's history when
  an exercise loads, or a jump into another file in an earlier exercise
  leads the learner astray.
- Changed lines next to each other are one change (hunk): Revert takes back
  both, so the exercises keep a line between changes.
- Paste from history's list holds the command until the learner picks: the
  coach times a command from when it starts, not when it reports.
- An exercise can pass and move on between two polls of the coach's state:
  count the step as done once the coach is on the next one.
- "activate" times out while Paste from history shows its native menu; send
  the arrow keys without it.
- On Linux the test runs in Docker (tools/linux_live_test.sh): Xvfb with no
  window manager (xdotool focuses and sizes the window itself), scrot for
  screenshots, and Sublime Text for Linux of the same build. Leaving out
  the OpenGL and PostScript libraries the X server and GTK pull in halves
  the image, to about 600 MB. It works on its own copy of the package, so its
  plugin reloads don't reach a Sublime Text running on the host.

### Platform findings (build 4215)

- Press digits by key code in the macOS test (`key code 18`), never as
  `keystroke "1"` with modifiers: that doesn't reach Sublime Text as
  Cmd+1 or Ctrl+1, and for a while made Cmd+K, Cmd+1 (fold everything),
  Cmd+K, Cmd+0 and Ctrl+1 look taken by macOS. They all work.
- On macOS, Cmd+Left and Cmd+Right go to where the text starts and to the
  line end; Ctrl+A goes to the very first column, so it isn't taught.
- Keys other programs often take, with a note in the coach (Skill.clash):
  Cmd+Shift+Space (Raycast, Alfred), Ctrl+Space (input sources, IBus),
  Ctrl+1 and Ctrl+2 (Mission Control, when its desktop shortcuts are on),
  Ctrl+Option+Return (Rectangle, Raycast's window commands),
  Ctrl+Alt+arrows (some Windows graphics drivers), Alt+F3 and Ctrl+F3 (KDE,
  Xfce).
- Find previous from inside a word selects that word: it finds the last
  match that starts before the cursor.
- The Replace field keeps its text from last time, and Tab puts the cursor
  after it: in a replace exercise the coach selects the old text.
- The Find panel selects the match while you type, so an exercise passes
  before Return and Escape: the next one waits until the panel closes.
- A wrong shortcut can only be named from a changed text: opening a panel
  or moving the cursor leaves the text as it was.
- Nothing in the package may be left out of the install that the plugin
  reads: source/shortcuts.json is loaded at run time, and a test checks the
  install against every resource path in the code.
