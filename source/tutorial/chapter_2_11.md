Indent / Unindent
==================

* Indent - {{key:indent}}
* Unindent - {{key:unindent}}

These shortcuts indent or unindent all the selected lines. If nothing is
selected, the line with the cursor is indented or unindented. In this
tutorial one level of indentation is two spaces.


Exercise
---------

Each line in the block below is indented to a different level. Use the
shortcuts you just learned so that every line starts with exactly four
spaces, which is two levels of indentation.

The slow way:

1. Put your cursor on each line in turn and indent or unindent it until it
   starts with four spaces.
2. Lines 8, 9 and 10 are at the same level, so you can select all three and
   press {{key:unindent}} five times to move them together.

The quick way:

1. Select the whole block.
2. Press {{key:unindent}} until all the lines start in the first column. Then
   press {{key:indent}} twice to move the whole block two levels in.

```

1 first line first level
  2 second line second level
    3 third line third level
      4 fourth line fourth level
        5 fifth line fifth level
          6 sixth line sixth level
            7 seventh line seventh level
              8 eighth line eighth level
              9 ninth line eighth level
              10 tenth line eighth level

```

Tip: when the selection spans several lines, you can also use
{{key:indent_selection}} to indent and {{key:unindent_selection}} to unindent. I leave the choice to you.

Next unit: `chapter_2_12.md`
