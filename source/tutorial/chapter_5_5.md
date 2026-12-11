Find in project
================

If I could keep only two shortcuts in Sublime Text, I would keep Goto Anything
and Find in Files. That gives you an idea of how often you are going to use
this one.

It is the equivalent of the `grep` command in the shell world.

* Find in Files - {{key:find_in_files}}
* Go to the next result - {{key:next_result}}
* Go to the previous result - {{key:prev_result}}

Let us search for something across the project and then come back to this
unit.


Exercise
---------

1. Press {{key:find_in_files}} to open the Find in Files panel.
2. In the Find field, type `class Foo`. The Where field says where to look;
   for this exercise you can leave it as it is, or type `<project>` to search
   all the files of the tutorial.
3. Press `{{var:enter}}`. The results appear in a new tab called Find
   Results, or in a panel at the bottom, depending on the options you have
   chosen in the panel. Each result shows the file name and the matching
   lines, with the search term highlighted.
4. Double-click a result line to open the file at that line. You can also use
   {{key:next_result}} and {{key:prev_result}} to step through the results
   one by one.
5. Try this with 4 or 5 different search terms and make yourself comfortable
   with this command. The use selection shortcuts,
   {{key:use_selection_for_find}} and {{key:use_selection_for_replace}}, work
   here as well.


Shortcuts you learned in this module
-------------------------------------

* Find - {{key:find}}
* Find next / previous - {{key:find_next}} / {{key:find_prev}}
* Use selection for find - {{key:use_selection_for_find}}
* Incremental find - {{key:incremental_find}}
* Replace - {{key:replace_panel}}
* Replace next - {{key:replace_next}}
* Use selection for replace - {{key:use_selection_for_replace}}
* Quick find - {{key:quick_find}}
* Quick find all - {{key:quick_find_all}}
* Find in Files - {{key:find_in_files}}

When you are done playing around, move to the next module: `chapter_6.md`
