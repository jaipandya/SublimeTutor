Goto Anything, revisited
=========================

Goto Anything has a few tricks up its sleeve. After the file name part, you
can add an operator to go somewhere inside that file:

* `@` followed by a name goes to a symbol, just like Goto Symbol
* `:` followed by a number goes to a line, just like Goto Line
* `#` followed by a word searches for that word in the file

Without a file name, the operator works on the current file. In fact, Goto
Symbol ({{key:goto_symbol}}) and Goto Line ({{key:goto_line}}) simply open
Goto Anything with `@` or `:` already typed.
{% if windows linux %}
Searching for a word with `#` has a shortcut of its own: {{key:goto_word}}.
{% endif %}


Exercise
---------

1. Press {{key:goto_anything}} and type `c1rb@bar2`, then press
   `{{var:enter}}`. You land on the method `bar2` in `chapter_1.rb`.
2. Come back here with jump back ({{key:jump_back}}).
3. Press {{key:goto_anything}} and type `c1rb:27`, then press
   `{{var:enter}}`. You land on line 27 of the same file.
4. Come back again, press {{key:goto_anything}} and type `#exercise`. The
   cursor moves to the next occurrence of `exercise` in this file.


Shortcuts you learned in this module
-------------------------------------

* Goto Symbol in Project - {{key:goto_symbol_in_project}}
* Goto Definition - {{key:goto_definition}}
* Goto Reference - {{key:goto_reference}}
* Go to the beginning of the line - {{key:line_start}}
* Go to the end of the line - {{key:line_end}}
* Go to the matching bracket - {{key:goto_matching_bracket}}
* Jump back - {{key:jump_back}}
* Jump forward - {{key:jump_forward}}
* Fold - {{key:fold}}
* Unfold - {{key:unfold}}

Next module: `chapter_5.md`
