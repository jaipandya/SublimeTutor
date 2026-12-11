Delete / Cut a line
====================

In the previous unit you learned how to delete a line from the cursor
location in the forward or backward direction. What if you want to delete the
whole line? This unit introduces you to a couple of shortcuts for that.

* Delete a line - {{key:delete_line}}
* Cut a line - {{key:cut}}

  When nothing is selected, {{key:cut}} cuts the whole line, including its
  line break, and puts it in the clipboard. You can later paste it with
  {{key:paste}} as usual. The line is pasted above the line with the
  cursor.


Exercise 1
-----------

Some of the lines written below are repeated. Make sure that every line
appears only once. Use {{key:delete_line}} to delete the extra lines.

```

1. This is line number one
2. This is line number two
2. This is line number two
3. This is line number three
3. This is line number three
4. This is line number four
5. This is line number five
6. This is line number six
6. This is line number six

```


Exercise 2
-----------

There are six unique lines written below. Sort them and delete all the
duplicates, so that in the end the list has just 6 items. To move a line,
put your cursor on it and use {{key:cut}} to cut it including its line
break, then move to where it belongs and use {{key:paste}} to paste it back.
Once the lines are sorted, delete the extra lines with {{key:delete_line}}.

```

6. This is line number six
1. This is line number one
6. This is line number six
5. This is line number five
4. This is line number four
3. This is line number three
2. This is line number two
2. This is line number two
3. This is line number three

```


Revision
---------

* Delete to beginning of the line - {{key:delete_to_bol}}
* Delete to end of the line - {{key:delete_to_eol}}
* Delete word backward - {{key:delete_word_back}}
* Delete word forward - {{key:delete_word_forward}}

Next unit: `chapter_2_5.md`
