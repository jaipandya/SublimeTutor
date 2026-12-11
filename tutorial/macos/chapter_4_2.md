Goto Definition
===============

Sublime Text can take you to the definition of the symbol under the cursor,
using the same index as Goto Symbol in Project.

* Goto Definition - `F12` (or `Cmd + Option + Down`)

You can also hover the mouse over a symbol: Sublime Text shows a popup with the
places where it is defined, and you can click one to go there.


Exercise
--------

1. This works once your project has been indexed, which should be the case if
   you have been following along.
2. Put your cursor on `Foo` in the block below and press `F12`.
3. Come back here and do the same for `bar1` and `bar2`.
4. Hover the mouse over `bar1` and wait for the popup.

```ruby

foo = Foo.new
foo.bar1

foo.bar2

```

Next unit: `chapter_4_3.md`
