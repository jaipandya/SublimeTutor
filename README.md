Sublime Tutor
==============

![The first Sublime Tutor lesson in Sublime Text, with Goto Anything open](https://raw.githubusercontent.com/jaipandya/SublimeTutor/gh-pages/images/preview.png)

         _______. __    __  .______    __       __  .___  ___.  _______
        /       ||  |  |  | |   _  \  |  |     |  | |   \/   | |   ____|
       |   (----`|  |  |  | |  |_)  | |  |     |  | |  \  /  | |  |__
        \   \    |  |  |  | |   _  <  |  |     |  | |  |\/|  | |   __|
    .----)   |   |  `--'  | |  |_)  | |  `----.|  | |  |  |  | |  |____
    |_______/   .___________.________ |.___________.|________|.________|
                |           |  |  |  | |           |/  __  \  |   _  \
                `---|  |----|  |  |  | `---|  |----|  |  |  | |  |_)  |
                    |  |    |  |  |  |     |  |    |  |  |  | |      /
                    |  |    |  `--'  |     |  |    |  `--'  | |  |\  \----.
                    |__|     \______/      |__|     \______/  | _| `._____|
                                                         FOR SUBLIME TEXT 4

Sublime Text is a powerful and easy to use text editor. An ultra simple user
interface beautifully hides all the complexity behind. You can start using the
editor without knowing any details, which is great for beginners.

When I started using Sublime Text, I was a migrant from the world of TextMate
and Vim. While a lot of keyboard shortcuts and features were similar to
TextMate, some looked alien as well. Earlier, when I was learning Vim, I had
found vimtutor to be of great help. In my early days with Sublime Text, I was
looking for a similar solution which could interactively teach new shortcuts
inside the editor itself.

This tutor is inspired by the classic vimtutor, and it works the same way:
you learn each shortcut by using it. Sublime Tutor opens a window with a
practice file on the left and a coach on the right. The coach gives you a
small, real task, such as "duplicate this line" or "rename every `rows`",
and watches you do it in the editor. It notices which keys you pressed, tells
you when it worked, and moves on.

You can also try it in your browser, without installing anything, at
[sublimetutor.com](https://sublimetutor.com).


How it teaches
---------------

* **Learn by doing, then recall.** You learn each shortcut on a short
  exercise with its keys shown, then recall it from memory a little later,
  once another shortcut has come in between. A recall that needed help
  comes back until you've done it unaided. That effort is what makes it
  stick.
* **Real files.** Exercises use the kind of files you work with: Python,
  JavaScript and CSS, SQL, shell scripts, Dockerfiles, CI workflows and
  crontabs. Pick Python, web, ops or a mix when you start.
* **Quizzes.** Each chapter ends with questions that ask you to do it, to
  name the keys, to say what a shortcut does, or to predict what a shortcut
  will do to a line.
* **Spaced repetition.** Shortcuts you've learnt come back in a warm-up at
  the start of later chapters, and in a daily review, at growing intervals,
  so they stay with you. The ones you miss come back sooner.
* **A finale.** Chapters end with a speed round against your own best time,
  or a messy file to tidy with what you've just learnt.


What you will learn
--------------------

Ten chapters, 82 shortcuts, about two and a quarter hours in all:

1. **Lines** - add, copy, delete, move and join whole lines
2. **Words** - delete a word or the rest of a line, change case, swap
   letters
3. **Tidy code** - indent, comment out, sort and wrap lines, close HTML tags
4. **Selections** - select a line, a string or what's inside brackets, and
   jump to the matching bracket
5. **Multiple cursors** - rename a variable, end every line, column
   selection
6. **Find and replace** - the Find panel, next and previous match, replace
   all, quick find
7. **Goto Anything** - open any file, jump to a function, a line or a
   definition, and back
8. **Panes and tabs** - switch, close and reopen tabs, split the window
   into columns and move between them
9. **Folding and changes** - fold code, and jump to, show and revert your
   changes
10. **Power tools** - the command palette, the console, spell check, paste
    history, completions and Find in Files

The coach shows the shortcuts for your computer: macOS, Windows or Linux.

Your progress is saved, so you can stop after any exercise and carry on
later.

The step-by-step lessons of Sublime Tutor 2 are still here to read, in three
editions: [macOS](tutorial/macos/README.md),
[Windows](tutorial/windows/README.md) and [Linux](tutorial/linux/README.md).


Requirements
-------------

Sublime Text 4, build 4213 or later. You can download it from
https://www.sublimetext.com/download.
On an older build, Sublime Tutor says so instead of starting.

Every shortcut has been checked against the key bindings that ship with
Sublime Text 4 (build 4215), and every exercise against the real commands.
Every chapter has been played with real key presses in Sublime Text on
macOS and on Linux. On Windows the shortcuts are checked against Sublime
Text's own Windows key bindings, but the course hasn't been played there
yet, so the coach is forgiving: a right result counts, however you got
there. If something doesn't work, choose Report a problem at the bottom of
the coach.
Sublime Text 3 is no longer covered.


Installation
-------------

Via [Package Control](https://packagecontrol.io/):

1. If you don't have Package Control yet, open the command palette
   (<kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> on macOS,
   <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> on Windows and Linux) and
   choose `Install Package Control`.
2. Open the command palette again and choose `Package Control: Install
   Package`.
3. Search for `Sublime Tutor` and press <kbd>Enter</kbd> to install it.

### Manual installation

1. Make sure you have [git][1] installed.
2. Open the `Packages` folder of Sublime Text: choose `Preferences: Browse
   Packages` in the command palette. The folder is usually at
   * macOS: `~/Library/Application Support/Sublime Text/Packages/`
   * Windows: `%APPDATA%\Sublime Text\Packages\`
   * Linux: `~/.config/sublime-text/Packages/`
3. Inside the `Packages` folder, clone this repository:
   `git clone https://github.com/jaipandya/SublimeTutor.git "Sublime Tutor"`
4. Restart Sublime Text.


Getting started
----------------

Once Sublime Tutor is installed, start it in either of these ways:

* Open the command palette (<kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> on
  macOS, <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> on Windows and Linux),
  type `tutor` and choose `Sublime Tutor: Start`.
* Choose `Help > Sublime Tutor` in the menu.

Sublime Tutor doesn't add a keyboard shortcut of its own. To start it with
<kbd>Ctrl</kbd>+<kbd>Option</kbd>+<kbd>K</kbd> on macOS, or
<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>K</kbd> on Windows and Linux, choose
`Preferences: Sublime Tutor Key Bindings` in the command palette, copy the
example binding into your key bindings file and save it.

The tutor opens in a new window. Pick the kind of work you do, and press
Return to start the first chapter.

A few shortcuts use keys that other programs often take first: launchers
such as Raycast and Alfred (Cmd+Shift+Space), switching input sources
(Ctrl+Space), window managers such as Rectangle (Ctrl+Option+Return),
switching desktops (Ctrl with a number on macOS, if its desktop
shortcuts are on, and Ctrl with a function key on KDE) and some Windows graphics drivers (Ctrl+Alt with an arrow). The
coach says so on those steps. If nothing happens when you press them, change
the other program's shortcut or skip the exercise.


Symbols used in this guide
---------------------------

| macOS    | Windows / Linux | Key                       |
|----------|-----------------|---------------------------|
| `Cmd`    |                 | <kbd>Command</kbd> (⌘)    |
| `Ctrl`   | `Ctrl`          | <kbd>Control</kbd>        |
| `Option` | `Alt`           | <kbd>Option</kbd> / <kbd>Alt</kbd> |
| `Shift`  | `Shift`         | <kbd>Shift</kbd>          |
| `Return` | `Enter`         | <kbd>Return</kbd> / <kbd>Enter</kbd> |
| `Delete` | `Backspace`     | Deletes to the left       |
| `Esc`    | `Esc`           | <kbd>Escape</kbd>         |

[1]: https://git-scm.com/ "Git is a version control system"


Contributing
-------------

1. **Give feedback** -
   If you went through the course and think a particular thing can be done in
   a different way, you want a feature covered, or there was something that you
   especially liked, please let me know via a
   [tweet](https://twitter.com/jaipandya/) or
   [email](mailto:hello@jai.im?Subject=Feedback%20On%20Sublime%20Tutor)
2. **Issues** -
   Found an issue? Typo, error or a topic needs more details, please create an
   issue at https://github.com/jaipandya/SublimeTutor/issues
3. **Pull requests** -
   Are you comfortable with git? If you know the solution to any of the issues
   listed above, fork the repository, make your changes and create a pull
   request. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first: the lessons
   are generated for each platform from a single source.
