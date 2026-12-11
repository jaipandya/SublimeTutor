Soft Undo / Redo
=================

The shortcuts for `undo` and `redo` are {{key:undo}} and {{key:redo}}, as in
most {{var:os}} applications. In this unit we are going to talk about 'soft'
undo and redo.

Sublime Text remembers where your cursors and selections were, not only the
changes you made to the text. Soft undo steps back through both: first it
moves your cursor or selection back to where it was, and only then does it
undo the change to the text.

The shortcuts for soft undo and soft redo are:

* Soft undo - {{key:soft_undo}}
* Soft redo - {{key:soft_redo}}


Exercise
---------

Click somewhere with your mouse, delete some words, select some text, then
click somewhere else and delete a few more words. Once you are done with
that, press {{key:soft_undo}} again and again. Watch how your cursor walks
back through every place it has been while the deleted words come back. Then
try redoing all of it with {{key:soft_redo}}, and finally use soft undo again
to get back to the original text.


Revision
---------

* Delete to beginning of the line - {{key:delete_to_bol}}
* Delete to end of the line - {{key:delete_to_eol}}
* Delete word backward - {{key:delete_word_back}}
* Delete a line - {{key:delete_line}}
* Cut a line - {{key:cut}}

Next unit: `chapter_2_6.md`
