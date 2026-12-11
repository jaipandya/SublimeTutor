Comment / Uncomment
====================

Comments are an important feature of almost every programming language. They
are written for humans, and the compiler or interpreter ignores them. Sublime
Text provides a shortcut to turn lines into comments and back.

Different programming languages write comments in different ways. For example,
HTML uses `<!-- comment -->`, while JavaScript uses `//` or `/* */`.

* Toggle comment - {{key:toggle_comment}}


Exercise
---------

In the block given below, some of the lines are commented out with the
JavaScript comment marker `//`. Use the toggle comment shortcut to uncomment
those lines. Then comment them out again.

```js

function Person() {

  this.age = 0;
  // console.log(this.age);

  setInterval(() => {
    // console.log(this.age);
    this.age++;
  }, 1000);
}

const p = new Person();

```

Sublime Text adds and removes the right comment markers for the language you
are working in. Inside the block above it uses `//` because the block is
marked as JavaScript (`js`). Try toggling a comment on a line of normal text
in this file: it becomes an HTML style comment, because this file is
Markdown.

You can change the language (the syntax) of a file by clicking its name in the
lower right corner of the Sublime Text window. Another way is through the
command palette, which you will formally meet in the last module. Press
{{key:command_palette}} and type `syntax ruby` to select `Set Syntax: Ruby`
from the list. Toggle a comment on a line and see what happens. When you are
done, set the syntax back to Markdown in the same way.

While programming, the comment shortcut comes in handy when you want to debug
a section of your program. Comment out the lines of code that you suspect,
then run the program again. Possibly the clue lies there.

Next unit: `chapter_2_13.md`
