Closing an HTML tag
===================

This shortcut is specific to HTML and XML tags. If you don't write HTML
regularly, you can skip this unit.

* Close the current HTML tag - `Cmd + Option + .`

This shortcut comes in handy when writing HTML. Most HTML elements have an
opening and a closing tag. When an element is still open, this shortcut inserts
the matching closing tag at the cursor position.

Sublime Text 4 also closes tags while you type: in an HTML file, typing `</`
completes the closing tag for you.


Exercise
--------

1. In the block given below, some tags are intentionally left open.
2. For every `<li>` tag, go to the end of its line and press `Cmd + Option + .`
   to insert the closing `</li>` tag at the cursor.
3. For the `<div>` tag, move to the empty line after the `</ul>` tag and press
   `Cmd + Option + .` to insert `</div>` there.

```html

<div>
<ul>
  <li> First list item
  <li> Second list item
  <li> Third list item
</ul>

```

Next unit: `chapter_2_14.md`
