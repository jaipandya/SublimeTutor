Goto Anything, revisited
========================

Goto Anything has a few tricks up its sleeve. After the file name part, you can
add an operator to go somewhere inside that file:

* `@` followed by a name goes to a symbol, just like Goto Symbol
* `:` followed by a number goes to a line, just like Goto Line
* `#` followed by a word searches for that word in the file

Without a file name, the operator works on the current file. In fact, Goto
Symbol (`Ctrl + R`) and Goto Line (`Ctrl + G`) simply open Goto Anything with
`@` or `:` already typed. Searching for a word with `#` has a shortcut of its
own: `Ctrl + ;`.


Exercise
--------

1. Press `Ctrl + P` and type `c1rb@bar2`, then press `Enter`. You land on the
   method `bar2` in `chapter_1.rb`.
2. Come back here with jump back (`Alt + -`).
3. Press `Ctrl + P` and type `c1rb:27`, then press `Enter`. You land on line 27
   of the same file.
4. Come back again, press `Ctrl + P` and type `#exercise`. The cursor moves to
   the next occurrence of `exercise` in this file.


Shortcuts you learned in this module
------------------------------------

* Goto Symbol in Project - `Ctrl + Shift + R`
* Goto Definition - `F12`
* Goto Reference - `Shift + F12`
* Go to the beginning of the line - `Home`
* Go to the end of the line - `End`
* Go to the matching bracket - `Ctrl + M`
* Jump back - `Alt + -`
* Jump forward - `Alt + Shift + -`
* Fold - `Ctrl + Shift + [`
* Unfold - `Ctrl + Shift + ]`

Next module: `chapter_5.md`
