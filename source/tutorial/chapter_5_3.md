Replace
========

Find is incomplete without replace, and vice versa.

There will always be cases when you want to search for something and replace
it with something else. That is where these shortcuts come in handy.

* Replace panel - {{key:replace_panel}}
* Replace next - {{key:replace_next}}
* Replace all - {{key:replace_all}} (while the Replace panel is open)


Exercise
---------

There are three strings of 10 underscores in the block below. Use the Replace
panel to replace them with nothing.

1. Press {{key:replace_panel}} to open the Replace panel.
2. In the Find field, type 10 underscores.
3. Make sure that the Replace field is empty.
4. Press {{key:replace_next}} to replace the next match. The first press may
   only find the first match; keep pressing until all three are replaced.
5. Press `Esc` when you are done.
6. Undo everything that you did with {{key:undo}}.
7. Press {{key:replace_panel}} again. The underscores are still in the Find
   field and the Replace field is still empty.
8. Now press {{key:replace_all}} to replace all the matches at once.
9. Press {{key:undo}} to go back to the original text.

```

__________

__________

__________

~~~~~~~~~~

```


Use selection for replace
--------------------------

In unit 5.1 you learned {{key:use_selection_for_find}}, which puts the
selected text into the Find field.

In a similar way, this shortcut puts the selected text into the Replace
field.

* Use selection for replace - {{key:use_selection_for_replace}}

Let's try it.


Exercise
---------

1. In the exercise block above, place your cursor on the first line of
   underscores.
2. Press {{key:use_selection_for_find}}, so that the 10 underscores become
   the text to find.
3. Now select the whole line of tildes (`~~~~~~~~~~`) on the last line of
   the block, for example by dragging over it with the mouse.
4. Press {{key:use_selection_for_replace}}. This puts the tildes into the
   Replace field.
5. Press {{key:replace_next}} until all three lines of underscores have been
   replaced with tildes.
6. Press {{key:undo}} to go back to the original text.

Next unit: `chapter_5_4.md`
