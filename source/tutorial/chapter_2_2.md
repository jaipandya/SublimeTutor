Delete word backward / forward
===============================

* Delete the word backward - {{key:delete_word_back}}

If the cursor is in the middle of a word, this deletes the part of the word
before the cursor. If the cursor is at the beginning of a word or on
whitespace, it deletes the previous word.

* Delete the word forward - {{key:delete_word_forward}}

If the cursor is in the middle of a word, this deletes the part of the word
after the cursor. If the cursor is at the end of a word or on whitespace, it
deletes the next word.
{% if osx %}

On a Mac keyboard without a Forward Delete key, holding Fn turns Delete into
Forward Delete, which deletes to the right of the cursor. That is why this
shortcut includes Fn.
{% endif %}


Exercise 1
-----------

The block below has some words which are spelled incorrectly. Place your
cursor inside those words, so that you can use the two shortcuts you just
learned to correct their spelling.

```

tttThere areee some words iiiin this blblblock which are writtennnn
incorrectly. Correct tttthem using deleteee word back / forwardddd shortcutssss.

```


Exercise 2
-----------

The block below has some words that don't belong in the sentence. Move your
cursor to the end of each of those words and use {{key:delete_word_back}} to
remove it.

```

There are a some words fun that don't belong paper in this sentence.

```


Revision
---------

In the previous unit you learned how to insert a line before and after. Place
your cursor on the line with `<==` below. Use the shortcuts to add a line
before and then a line after it.

```

This line should have a line's gap with the second line
The line where you need to place your cursor <==
This line should have a line's gap with the previous line

```

* Goto Anything - {{key:goto_anything}}
* Goto Symbol - {{key:goto_symbol}}
* Goto Line - {{key:goto_line}}

Now go to the next unit, `chapter_2_3.md`.
