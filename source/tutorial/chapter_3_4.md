Select a word and its other occurrences
========================================

* Select the word under the cursor - {{key:find_under_expand}}
* Add the next occurrence of the word - press {{key:find_under_expand}} again

If you want to quickly select all the occurrences of a word, this shortcut
comes in handy. Put the cursor on the word, then press
{{key:find_under_expand}} as many times as the word appears in the document.
Each press adds the next occurrence as another selection, so you can then
edit all of them at once.


Exercise
---------

In the block given below, change every `phone` to `android`.

1. Place your cursor on the first `phone`.
2. Press {{key:find_under_expand}} once for every `phone` in the list.
3. Once all of them are selected, type `android` to replace them.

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


Quick skip
-----------

When you use {{key:find_under_expand}} to select occurrences of a word, there
may be one that you don't want. Press {{key:quick_skip}} to skip it: the
latest occurrence is unselected and the next one is selected instead.

* Quick skip - {{key:quick_skip}}

How {{key:find_under_expand}} matches depends on how you started:

* If you start with just a cursor in a word, the first press selects that
  word, and later presses only add whole words. `phone` does not match the
  `phone` inside `iphone`.
* If you start with some text already selected, later presses find that text
  anywhere, so the `phone` inside `iphone` is matched too.


Exercise
---------

In the block given below, change every whole word `phone` to `android`,
leaving `iphone` alone.

1. Select the first `phone` by dragging over it with the mouse.
2. Press {{key:find_under_expand}} to add the next occurrence.
3. When the `phone` inside `iphone` gets selected, skip it with
   {{key:quick_skip}}.
4. Repeat until every whole word `phone` is selected, then type `android`.

```

phone
windows
iOS
macOS
iphone
linux
ubuntu
phone
iphone
ubuntu
iOS
phone
windows

```

Now press {{key:undo}} and do it once more, but this time start by putting
the cursor in the first `phone` without selecting it. Notice that you no
longer need to skip anything.

Next unit: `chapter_3_5.md`
