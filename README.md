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

This tutorial is inspired by the classic vimtutor. You will learn some handy
shortcuts to work with Sublime Text 4. By the end of this tutorial, you will
be familiar with the most important and frequently used shortcuts and features
of Sublime Text.

The tutorial uses spaced repetition to make sure that your newly acquired
skills stick.


What you will learn
--------------------

1. **Goto Anything** - open files, jump to symbols and lines
2. **Editing text** - insert, delete, move, sort, duplicate, indent and
   comment lines, change case, paste from history and auto complete
3. **Selection** - multiple cursors, column selection, and selecting by word,
   line, brackets, indentation and scope
4. **Navigation** - Goto Symbol in Project, Goto Definition and Goto
   Reference, jumping back and forward, and code folding
5. **Find / Replace** - the Find and Replace panels, incremental find, quick
   find and Find in Files
6. **Tabs, splits and layouts** - tab multi-select, split views and column
   layouts
7. **Tracking your changes** - diff markers, the inline diff and reverting a
   single change
8. **Other commands** - settings, key bindings, the Python console, the
   command palette and Package Control

The tutorial comes in three editions, for macOS, Windows and Linux, each with
the right shortcuts for that platform. Sublime Tutor opens the one for your
computer. You can also read them on GitHub: [macOS](tutorial/macos/README.md),
[Windows](tutorial/windows/README.md) and [Linux](tutorial/linux/README.md).


Requirements
-------------

Sublime Text 4. You can download it from https://www.sublimetext.com/download.

Every shortcut in the tutorial has been checked against the key bindings that
ship with Sublime Text 4 (build 4215). Sublime Text 3 is no longer covered:
some of its shortcuts are different.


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

The tutorial opens in a new window. Follow the instructions in its first page.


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
