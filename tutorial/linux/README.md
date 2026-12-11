Sublime Tutor
=============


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
shortcuts to work with Sublime Text 4. By the end of this tutorial, you will be
familiar with the most important and frequently used shortcuts and features of
Sublime Text.

The tutorial uses spaced repetition to make sure that your newly acquired
skills stick.

This copy of the tutorial is written for Linux. Every shortcut in it has been
checked against the key bindings that ship with Sublime Text.


Symbols used in this guide
--------------------------

    Ctrl      - the Control key
    Alt       - the Alt key
    Shift     - the Shift key
    Esc       - the Escape key
    Enter     - the Enter key
    Backspace - the Backspace key (deletes to the left)
    Delete    - the Delete key (deletes to the right)
    Up, Down, Left, Right - the arrow keys

A shortcut such as `Ctrl + P` means: hold down the first key and press the
second one. A shortcut with a comma, such as `Ctrl + K, Ctrl + U`, is a
sequence: press the first combination, then press the second one.


Getting started
---------------

You can open Sublime Tutor anytime from the command palette: press
`Ctrl + Shift + P`, type `tutor` and pick `Sublime Tutor: Start`. The
`Help > Sublime Tutor` menu item opens it too.

Sublime Tutor doesn't add a keyboard shortcut of its own, so that it never
takes keys you use for something else. If you would like one, pick
`Preferences: Sublime Tutor Key Bindings` in the command palette. It shows an
example binding for `Ctrl + Alt + K` next to your own key bindings: copy it
into your file, inside the square brackets, and save.

Tip: start Sublime Text from the terminal

When you install Sublime Text with your distribution's package manager, a
command line helper called `subl` is added to your `PATH`. If you installed
from the tarball, link the `sublime_text` program into a folder on your `PATH`.
For example, if you extracted it to `/opt/sublime_text`:

    $ sudo ln -s /opt/sublime_text/sublime_text /usr/local/bin/subl

Now you can use the `subl` command to open Sublime Text. Put a `.` after the
command to open the current folder in Sublime Text.

    $ subl

or

    $ subl .


Navigate to the first chapter
-----------------------------

The first feature you'll learn is Goto Anything. Press `Ctrl + P` and type
`c1md`. Goto Anything shows every file whose name contains those letters in
that order. Use the `Down` and `Up` arrow keys until `chapter_1.md` is
highlighted, then press `Enter`.

While you move through the list, Sublime Text shows you a preview of each file.
Press `Esc` anytime to close the list without opening anything.

Tip: you can open `contents.md` anytime to see the contents of this tutorial.
