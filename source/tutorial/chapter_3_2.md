Column selection
=================

If you want a cursor on each line of a column, clicking every line with
{{mouse:add_cursor}} soon becomes cumbersome. Sublime Text has more
convenient ways to do it.

* Column selection with the mouse - {{mouse:column_select}}
  (or {{mouse:column_select_alt}})
* Add the line above to the selection - {{key:column_select_up}}
* Add the line below to the selection - {{key:column_select_down}}
{% if osx %}

macOS uses Control with the Up and Down arrow keys for Mission Control. If the
keyboard shortcuts above don't work for you, go to System Settings >
Keyboard > Keyboard Shortcuts > Mission Control and turn off or change the
conflicting shortcuts. Alternatively, you can change the key bindings for
column selection in Sublime Text.
{% elif linux %}

Some desktop environments use these keys for their own shortcuts. If they
don't work for you, check your desktop's keyboard settings, or change the key
bindings for column selection in Sublime Text.
{% endif %}


Exercise
---------

Following on from the exercise in unit 3.1, do the same thing again, but this
time with the column selection keyboard shortcut. In the list given below,
add an asterisk followed by a space (`* `) at the beginning of each item.

1. Put your cursor at the beginning of the word `tab`.
2. Press {{key:column_select_down}} once for every item below it, until
   there is a cursor at the beginning of every line, down to `end`.
3. Type `* ` (asterisk followed by space).

```

tab
caps lock
shift
escape
space
home
end

```

Now press {{key:undo}} and try the same with the mouse.

Next unit: `chapter_3_3.md`
