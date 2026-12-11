Find
====

The quickest way to see where a word appears is to double-click it. The word is
selected, and Sublime Text outlines its other occurrences in the file.

For anything more, open the Find panel at the bottom of the window.

* Find - `Ctrl + F`
* Find next - `F3`
* Find previous - `Shift + F3`

While the Find panel is open:

* Find next - `Enter`
* Find previous - `Shift + Enter`
* Find all (select every match) - `Alt + Enter`
* Close the panel - `Esc`


Exercise
--------

1. Press `Ctrl + F` to open the Find panel.
2. Type `phone`.
3. Press `Enter` several times to cycle through the matches, until you get
   comfortable with it.
4. Press `Shift + Enter` several times to cycle in the opposite direction.
5. Now press `Alt + Enter` to select all the occurrences of `phone` at once.
   You are in the multiple selection mode you learned in module 3.
6. Press `Esc` to go back to a single selection.
7. Press `F3` or `Shift + F3`. Notice that Sublime Text still searches for
   `phone`, without opening the Find panel again.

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
----------------------

* Use selection for find - `Ctrl + E`

This puts the selected text, or the word under the cursor, into the Find
panel's search field without opening the panel. The next time you open the Find
panel or press `F3`, this text is used.


Exercise
--------

In the block given above, put your cursor on the word `ubuntu` and press
`Ctrl + E`. Then press `F3` a few times. Notice that it now finds `ubuntu`
instead of `phone`.

Next unit: `chapter_5_2.md`
