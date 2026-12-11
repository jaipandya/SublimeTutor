Selecting the content between brackets
======================================

When writing code, you often need to select the content between a pair of
brackets. Sublime Text makes it really easy.

* Expand selection to brackets - `Ctrl + Shift + M`

Place your cursor anywhere between a pair of brackets and press
`Ctrl + Shift + M` to select everything between them. Press it again to include
the brackets themselves.


Exercise
--------

In the code below, select the condition between the brackets of the `while`
loop, and replace it with `!done`. To select the content between the two
brackets, use `Ctrl + Shift + M`.

```js

let done = false;
let counter = 1;
while ( 'some long variable which is a truthy value' ) {
  console.log('running');
  if (counter > 10) {
    done = true;
  }
  counter += 1;
}

```

Next unit: `chapter_3_7.md`
