Goto Anything, revisited
========================

Goto Anything has a few tricks up its sleeve. After the file name part, you can
add an operator to go somewhere inside that file:

* `@` followed by a name goes to a symbol, just like Goto Symbol
* `:` followed by a number goes to a line, just like Goto Line
* `#` followed by a word searches for that word in the file

Without a file name, the operator works on the current file. In fact, Goto
Symbol (`Cmd + R`) and Goto Line (`Ctrl + G`) simply open Goto Anything with
`@` or `:` already typed.


Exercise
--------

1. Press `Cmd + P` and type `c1rb@bar2`, then press `Return`. You land on the
   method `bar2` in `chapter_1.rb`.
2. Come back here with jump back (`Ctrl + -`).
3. Press `Cmd + P` and type `c1rb:27`, then press `Return`. You land on line 27
   of the same file.
4. Come back again, press `Cmd + P` and type `#exercise`. The cursor moves to
   the next occurrence of `exercise` in this file.


Shortcuts you learned in this module
------------------------------------

* Goto Symbol in Project - `Cmd + Shift + R`
* Goto Definition - `F12`
* Goto Reference - `Shift + F12`
* Go to the beginning of the line - `Cmd + Left`
* Go to the end of the line - `Cmd + Right`
* Go to the matching bracket - `Ctrl + M`
* Jump back - `Ctrl + -`
* Jump forward - `Ctrl + Shift + -`
* Fold - `Cmd + Option + [`
* Unfold - `Cmd + Option + ]`

Next module: `chapter_5.md`
