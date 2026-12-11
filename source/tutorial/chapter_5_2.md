Incremental find
=================

I'd rather skip this unit, as I personally believe the incremental find mode
only adds confusion, and the Find panel does the same job well. I'm covering
it here only to make sure that you don't confuse the two.

Let's learn the shortcuts first:

* Incremental find - {{key:incremental_find}}
* Incremental find, searching backward - {{key:incremental_find_reverse}}

While the incremental find panel is open:

* Select the match and close the panel - {{key:incremental_find_accept}}
* Select all matches and close the panel - {{key:incremental_find_all}}

Incremental find looks just like the Find panel, but it behaves differently.
It moves to the first match while you type, and pressing `{{var:enter}}`
selects that match and closes the panel, ready for you to keep editing. In
the regular Find panel, `{{var:enter}}` moves to the next match and the panel
stays open until you press `Esc`.

I don't recommend practicing it much. Still, if you wish, here is an
exercise.


Exercise
---------

1. Press {{key:incremental_find}} to open the incremental find panel.
2. Type `phone`. The first match after the cursor is highlighted as you
   type.
3. Press `{{var:enter}}`. The panel closes, and the match is selected in the
   document.
4. Press {{key:find_next}} a few times to move to the next matches, and
   {{key:find_prev}} to go back.
5. Press {{key:incremental_find}} again, type `phone` and press
   {{key:incremental_find_all}} to select all the matches.
6. Press `Esc` to go back to a single selection.

```

phone
windows
iOS
macOS
linux
ubuntu
phone
ubuntu
iOS
phone
windows

```

P.S. You will have noticed that I have opinions about this one. I'd rather
suggest you use the regular Find panel from the previous unit.
{{key:use_selection_for_find}} and {{key:find_next}} may well be among the
most frequently used shortcuts on your keyboard.

Next unit: `chapter_5_3.md`
