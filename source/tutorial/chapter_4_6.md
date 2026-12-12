Code folding
=============

When you are working with nested code, you can fold (hide) parts of it to get
the bigger picture.

* Fold - {{key:fold}}
* Unfold - {{key:unfold}}
{% if osx %}
* Fold everything at the first level - the command palette's
  `Code Folding: Fold All`. Its shortcut, {{key:fold_all}}, doesn't reach
  Sublime Text on a Mac: the menu takes the second step first.
{% else %}
* Fold everything at the first level - {{key:fold_all}}
{% endif %}
* Unfold everything - {{key:unfold_all}}

You can also click the small arrows in the gutter, next to the line numbers,
to fold and unfold a block.


Exercise
---------

Let's try this with the following HTML.

1. Put your cursor on the line with `<p>`.
2. Press the fold shortcut ({{key:fold}}). The lines of the block around your
   cursor are folded into a single line.
3. Press the unfold shortcut ({{key:unfold}}) to show them again.
4. Put your cursor on other lines, fold and unfold them, and see which part
   of the code gets folded.
5. Select the lines from `<head>` down to `</head>` and press
   {{key:fold}}. When some text is selected, exactly that text is folded.
6. Finally, press {{key:unfold_all}} to unfold everything.

```html

<!DOCTYPE html>
<html>
  <head>
    <title>Title</title>
  </head>
  <body>
    <div>
      <h1>Some heading</h1>
      <p>Example paragraph</p>
    </div>
  </body>
</html>

```

Next unit: `chapter_4_7.md`
