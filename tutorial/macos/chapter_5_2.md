Incremental find
================

I'd rather skip this unit, as I personally believe the incremental find mode
only adds confusion, and the Find panel does the same job well. I'm covering it
here only to make sure that you don't confuse the two.

Let's learn the shortcuts first:

* Incremental find - `Cmd + I`
* Incremental find, searching backward - `Cmd + Shift + I`

While the incremental find panel is open:

* Select the match and close the panel - `Return`
* Select all matches and close the panel - `Option + Return`

Incremental find looks just like the Find panel, but it behaves differently. It
moves to the first match while you type, and pressing `Return` selects that
match and closes the panel, ready for you to keep editing. In the regular Find
panel, `Return` moves to the next match and the panel stays open until you
press `Esc`.

I don't recommend practicing it much. Still, if you wish, here is an exercise.


Exercise
--------

1. Press `Cmd + I` to open the incremental find panel.
2. Type `phone`. The first match after the cursor is highlighted as you type.
3. Press `Return`. The panel closes, and the match is selected in the document.
4. Press `Cmd + G` a few times to move to the next matches, and
   `Cmd + Shift + G` to go back.
5. Press `Cmd + I` again, type `phone` and press `Option + Return` to select
   all the matches.
6. Press `Esc` to go back to a single selection.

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

P.S. You will have noticed that I have opinions about this one. I'd rather
suggest you use the regular Find panel from the previous unit. `Cmd + E` and
`Cmd + G` may well be among the most frequently used shortcuts on your
keyboard.

Next unit: `chapter_5_3.md`
