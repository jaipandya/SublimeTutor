Inline diff and reverting a change
===================================

Gutter markers tell you where something changed. The inline diff shows you
exactly what changed, by showing the old text right inside the file.

* Show or hide the inline diff - {{key:toggle_inline_diff}}
* Revert the change under the cursor - {{key:revert_hunk}}

Reverting is different from undo. Undo goes back through your changes in the
order you made them. Reverting puts back just the one change under the
cursor, whenever you made it, and leaves all your other changes alone.

You can also right-click a changed line: the menu has an item to show or hide
the diff, and one to revert it (Revert Diff Hunk).


Exercise
---------

1. Go back to `chapter_7_1.md`, where you made some changes in the previous
   unit. If the markers are gone, make a few new changes first.
2. Put your cursor on a changed line and press {{key:toggle_inline_diff}}.
   The old version of the line is shown with your change.
3. Press {{key:revert_hunk}} to revert that change. The other changes stay.
4. Use {{key:next_modification}} to go to the next change and revert it as
   well, until the file is back to its original state.
5. Press {{key:toggle_inline_diff}} again to hide the inline diff.


Shortcuts you learned in this module
-------------------------------------

* Go to the next change - {{key:next_modification}}
* Go to the previous change - {{key:prev_modification}}
* Show or hide the inline diff - {{key:toggle_inline_diff}}
* Revert the change under the cursor - {{key:revert_hunk}}

Next module: `chapter_8.md`
