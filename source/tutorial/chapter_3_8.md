Expand selection to scope
==========================

* Expand selection to scope - {{key:expand_to_scope}}

I love this shortcut. It is super useful in lots of situations. Sublime Text
knows the structure of your code: strings, function arguments, blocks and so
on. Each press of this shortcut expands the selection to the next enclosing
part of that structure.

Sublime Text 4 also has a smarter version, which expands to the next logical
unit, such as the word, the brackets, then the whole statement:

* Expand selection - {{key:expand_smart}}


Exercise
---------

1. Put your cursor somewhere in the code block below, for example inside the
   word `Hello`.
2. Press {{key:expand_to_scope}} several times.
3. The selection grows with every press. (Keep the other keys held down and
   just press the last key again.)
4. Click somewhere else in the block and try the same with
   {{key:expand_smart}}.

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
-------------------------------------

* Add a cursor - {{mouse:add_cursor}}
* Column selection - {{key:column_select_up}} / {{key:column_select_down}}
* Split into lines - {{key:split_into_lines}}
* Select the word and the next occurrence - {{key:find_under_expand}}
* Quick skip - {{key:quick_skip}}
* Select line - {{key:expand_to_line}}
* Expand selection to brackets - {{key:expand_to_brackets}}
* Expand selection to scope - {{key:expand_to_scope}}
* Expand selection - {{key:expand_smart}}

Next module: `chapter_4.md`
