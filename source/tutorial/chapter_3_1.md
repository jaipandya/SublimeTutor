Multiple cursors
=================

Sublime Text lets you put a cursor in many places at the same time. Hold
`{{var:primary}}` and click at several places in the document to put a cursor
at each of them. Now, when you type something, the text appears at every
cursor.

* Add a cursor - {{mouse:add_cursor}}
* Go back to a single cursor - `Esc`


Exercise
---------

In the list given below, add an asterisk followed by a space (`* `) at the
beginning of each item. Hold `{{var:primary}}` and click at the beginning of
each item to place a cursor there. When that is done, type `* `.

```

tab
caps lock
shift
escape
space
home
end

```


Multiple selection
===================

You can use the same trick to select text at several places. Hold
`{{var:primary}}` and drag over several pieces of text in the document. Once
you have multiple selections, the usual `Shift` + arrow key shortcuts extend
all of them at once.

* Add a selection - {{mouse:add_selection}}


Exercise
---------

In the list given below, hold `{{var:primary}}` and drag over the items
marked `<==` to select them all. Then type three tildes (`~~~`) to replace
all of them at once.

```

tab
caps lock <==
shift
escape <==
space
home
end <==

```


Transposing with multiple selections
=====================================

In the last module, we saw how to transpose letters, which is quite handy.
The superpowers of Sublime Text come out in the open when you transpose
words, or blocks of text. It is like magic!


Exercise
---------

In the JavaScript block given below, `horse` and `pigeon` have accidentally
been put in each other's lists. The transpose shortcut you learned in unit
2.15 can fix this.

Just like in the previous exercise, hold `{{var:primary}}` and select the two
words `horse` and `pigeon` (double-clicking a word selects it). With both
words selected, press the transpose shortcut ({{key:transpose}}) to swap
them.

```js

let birds = ['parrot', 'owl', 'hummingbird', 'woodpecker', 'horse'];
let animals = ['cat', 'dog', 'lion', 'elephant', 'pigeon'];

```

Next unit: `chapter_3_2.md`
