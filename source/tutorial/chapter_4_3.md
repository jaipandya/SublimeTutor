Go to the beginning of a line
==============================

This is one of the most frequently used commands. I suggest you master it
and put it in your muscle memory.

{% if osx %}
* Go to the beginning of the line - {{key:line_start}} or {{key:line_start_alt}}

There are two shortcuts for this command, and you can use either of them. I
personally prefer the first one, because both keys of {{key:line_start}} are
within easy reach, while the arrow keys are a bit further away. When a long
line is wrapped, {{key:line_start_alt}} goes to the start of the visible
line, while {{key:line_start}} goes to the start of the whole line.
{% else %}
* Go to the beginning of the line - {{key:line_start}}

Press it once to go to the first character of the text on the line. Press it
again to go to the very first column.
{% endif %}


Go to the end of a line
========================

This is the exact opposite of the command above. It also happens to be one of
the most frequently used commands.

{% if osx %}
* Go to the end of the line - {{key:line_end}} or {{key:line_end_alt}}

As with going to the beginning of a line, this command has two shortcuts. You
are free to memorize either of them.
{% else %}
* Go to the end of the line - {{key:line_end}}
{% endif %}


Exercise
---------

1. There are a few sentences written below.
2. Put your cursor somewhere in the middle of the first sentence.
3. Move your cursor to the beginning ({{key:line_start}}) of that sentence.
4. Move your cursor to the end ({{key:line_end}}) of that sentence.
5. Move to the next line and repeat.

```

1. This is the first line
2. This is the second line
3. This is the third line
4. This is the fourth line
5. This is the fifth line
6. This is the sixth line
7. This is the seventh line
8. This is the eighth line
9. This is the ninth line
10. This is the tenth line

```

Next unit: `chapter_4_4.md`
