Expand selection to scope
=========================

* Expand selection to scope - `Ctrl + Shift + Space`

I love this shortcut. It is super useful in lots of situations. Sublime Text
knows the structure of your code: strings, function arguments, blocks and so
on. Each press of this shortcut expands the selection to the next enclosing
part of that structure.

Sublime Text 4 also has a smarter version, which expands to the next logical
unit, such as the word, the brackets, then the whole statement:

* Expand selection - `Ctrl + Shift + A`


Exercise
--------

1. Put your cursor somewhere in the code block below, for example inside the
   word `Hello`.
2. Press `Ctrl + Shift + Space` several times.
3. The selection grows with every press. (Keep the other keys held down and
   just press the last key again.)
4. Click somewhere else in the block and try the same with `Ctrl + Shift + A`.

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

* Add a cursor - `Ctrl + Click`
* Column selection - `Alt + Shift + Up` / `Alt + Shift + Down`
* Split into lines - `Ctrl + Shift + L`
* Select the word and the next occurrence - `Ctrl + D`
* Quick skip - `Ctrl + K, Ctrl + D`
* Select line - `Ctrl + L`
* Expand selection to brackets - `Ctrl + Shift + M`
* Expand selection to scope - `Ctrl + Shift + Space`
* Expand selection - `Ctrl + Shift + A`

Next module: `chapter_4.md`
