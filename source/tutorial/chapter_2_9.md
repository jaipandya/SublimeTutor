Sorting lines
==============

You have made lovely progress so far. You have sorted a block of text twice,
in units 2.4 and 2.8, and the second time took less time than the first.
What if I told you that you can sort lines in Sublime Text with just one
keystroke?

* Sort lines - {{key:sort_lines}}
* Sort lines, case sensitive - {{key:sort_lines_case_sensitive}}

Unlike most text transformation commands, this one uses a function key.
{% if osx %}
To remember it, think of the 5 as the S in Sorting, since the two look
alike. On a
laptop keyboard you may need to hold the Fn key as well.
{% endif %}

The sort command sorts the selected lines. Sorted lines that are identical end
up next to each other, which makes duplicates easy to spot. Sublime Text can
remove them for you as well: {{menu:permute_unique}} keeps only the first of
each set of identical lines.


Exercise
---------

Let's do the same exercise one more time, now with these new tools.

1. Select the six numbered lines of the block below, from `6. This is line
   number six` down to the last `3. This is line number three`. Use
   {{key:sort_lines}} to sort them.
2. Now delete the duplicate lines using the delete line shortcut you learned
   in unit 2.4, {{key:delete_line}}.
3. Undo the deletions with {{key:undo}}, keep the lines selected, and try
   {{menu:permute_unique}} instead.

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

Next unit: `chapter_2_10.md`
