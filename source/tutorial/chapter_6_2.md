Tab multi-select
=================

Sublime Text 4 lets you select several tabs at once, much like multiple
selections in text. When more than one tab is selected, Sublime Text shows the
selected tabs side by side.

* Add a tab to the selection - hold `{{var:primary}}` and click the tab
* Remove a tab from the selection - hold `{{var:primary}}` and click it again
* Add the tab to the right - {{key:add_tab_right}}
* Keep only the focused tab - {{key:unselect_other_tabs}}

The same works in the side bar: hold `{{var:primary}}` and click a file to
add it to the selection. Goto Anything can do it too: highlight a file in the
list and press `Shift + {{var:enter}}` instead of `{{var:enter}}` to open it
next to the current file.


Exercise
---------

1. Make sure you have at least one other tab open, for example by opening
   `chapter_6_1.md` with {{key:goto_anything}} and coming back.
2. Hold `{{var:primary}}` and click the other tab. Both files are now shown
   side by side.
3. Click into each of them and notice that you can edit either one.
4. Press {{key:unselect_other_tabs}} to go back to a single tab.
5. Press {{key:add_tab_right}} to add the tab to the right of this one to the
   selection, then go back to one tab again.

Next unit: `chapter_6_3.md`
