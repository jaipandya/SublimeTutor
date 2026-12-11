Inline diff and reverting a change
==================================

Gutter markers tell you where something changed. The inline diff shows you
exactly what changed, by showing the old text right inside the file.

* Show or hide the inline diff - `Ctrl + K, Ctrl + /`
* Revert the change under the cursor - `Ctrl + K, Ctrl + Z`

Reverting is different from undo. Undo goes back through your changes in the
order you made them. Reverting puts back just the one change under the cursor,
whenever you made it, and leaves all your other changes alone.

You can also right-click a changed line: the menu has an item to show or hide
the diff, and one to revert it (Revert Diff Hunk).


Exercise
--------

1. Go back to `chapter_7_1.md`, where you made some changes in the previous
   unit. If the markers are gone, make a few new changes first.
2. Put your cursor on a changed line and press `Ctrl + K, Ctrl + /`. The old
   version of the line is shown with your change.
3. Press `Ctrl + K, Ctrl + Z` to revert that change. The other changes stay.
4. Use `Ctrl + .` to go to the next change and revert it as well, until the
   file is back to its original state.
5. Press `Ctrl + K, Ctrl + /` again to hide the inline diff.


Shortcuts you learned in this module
------------------------------------

* Go to the next change - `Ctrl + .`
* Go to the previous change - `Ctrl + ,`
* Show or hide the inline diff - `Ctrl + K, Ctrl + /`
* Revert the change under the cursor - `Ctrl + K, Ctrl + Z`

Next module: `chapter_8.md`
