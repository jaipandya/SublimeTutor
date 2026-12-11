Soft Undo / Redo
================

The shortcuts for `undo` and `redo` are `Ctrl + Z` and `Ctrl + Shift + Z`, as
in most Windows applications. In this unit we are going to talk about 'soft'
undo and redo.

Sublime Text remembers where your cursors and selections were, not only the
changes you made to the text. Soft undo steps back through both: first it moves
your cursor or selection back to where it was, and only then does it undo the
change to the text.

The shortcuts for soft undo and soft redo are:

* Soft undo - `Ctrl + U`
* Soft redo - `Ctrl + Shift + U`


Exercise
--------

Click somewhere with your mouse, delete some words, select some text, then
click somewhere else and delete a few more words. Once you are done with that,
press `Ctrl + U` again and again. Watch how your cursor walks back through
every place it has been while the deleted words come back. Then try redoing all
of it with `Ctrl + Shift + U`, and finally use soft undo again to get back to
the original text.


Revision
--------

* Delete to beginning of the line - `Ctrl + Shift + Backspace`
* Delete to end of the line - `Ctrl + Shift + Delete`
* Delete word backward - `Ctrl + Backspace`
* Delete a line - `Ctrl + Shift + K`
* Cut a line - `Ctrl + X`

Next unit: `chapter_2_6.md`
