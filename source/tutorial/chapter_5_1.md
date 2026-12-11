Find
=====

The quickest way to see where a word appears is to double-click it. The word
is selected, and Sublime Text outlines its other occurrences in the file.

For anything more, open the Find panel at the bottom of the window.

* Find - {{key:find}}
* Find next - {{key:find_next}}
* Find previous - {{key:find_prev}}

While the Find panel is open:

* Find next - {{key:find_panel_next}}
* Find previous - {{key:find_panel_prev}}
* Find all (select every match) - {{key:find_all}}
* Close the panel - `Esc`


Exercise
---------

1. Press {{key:find}} to open the Find panel.
2. Type `phone`.
3. Press `{{var:enter}}` several times to cycle through the matches, until
   you get comfortable with it.
4. Press {{key:find_panel_prev}} several times to cycle in the opposite
   direction.
5. Now press {{key:find_all}} to select all the occurrences of `phone` at
   once. You are in the multiple selection mode you learned in module 3.
6. Press `Esc` to go back to a single selection.
7. Press {{key:find_next}} or {{key:find_prev}}. Notice that Sublime Text
   still searches for `phone`, without opening the Find panel again.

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


Use selection for find
-----------------------

* Use selection for find - {{key:use_selection_for_find}}

This puts the selected text, or the word under the cursor, into the Find
panel's search field without opening the panel. The next time you open the
Find panel or press {{key:find_next}}, this text is used.


Exercise
---------

In the block given above, put your cursor on the word `ubuntu` and press
{{key:use_selection_for_find}}. Then press {{key:find_next}} a few times.
Notice that it now finds `ubuntu` instead of `phone`.

Next unit: `chapter_5_2.md`
