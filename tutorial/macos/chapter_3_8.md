Expand selection to scope
=========================

* Expand selection to scope - `Cmd + Shift + Space`

I love this shortcut. It is super useful in lots of situations. Sublime Text
knows the structure of your code: strings, function arguments, blocks and so
on. Each press of this shortcut expands the selection to the next enclosing
part of that structure.

Sublime Text 4 also has a smarter version, which expands to the next logical
unit, such as the word, the brackets, then the whole statement:

* Expand selection - `Cmd + Shift + A`


Exercise
--------

1. Put your cursor somewhere in the code block below, for example inside the
   word `Hello`.
2. Press `Cmd + Shift + Space` several times.
3. The selection grows with every press. (Keep the other keys held down and
   just press the last key again.)
4. Click somewhere else in the block and try the same with `Cmd + Shift + A`.

```js

function CommentBox({ author }) {
  return (
    <div className="commentBox">
      Hello, world! I am a comment box by {author}.
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById('content'));
root.render(<CommentBox author="Sublime Tutor" />);

```


Shortcuts you learned in this module
------------------------------------

* Add a cursor - `Cmd + Click`
* Column selection - `Ctrl + Shift + Up` / `Ctrl + Shift + Down`
* Split into lines - `Cmd + Shift + L`
* Select the word and the next occurrence - `Cmd + D`
* Quick skip - `Cmd + K, Cmd + D`
* Select line - `Cmd + L`
* Expand selection to brackets - `Ctrl + Shift + M`
* Expand selection to scope - `Cmd + Shift + Space`
* Expand selection - `Cmd + Shift + A`

Next module: `chapter_4.md`
