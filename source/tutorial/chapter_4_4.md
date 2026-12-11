Go to the matching bracket
===========================

This one is super useful while writing code. When your cursor is next to a
bracket and you want to move to the matching bracket, use this shortcut.

* Go to the matching bracket - {{key:goto_matching_bracket}}


Exercise
---------

This is best shown with a block of code with brackets.

1. Put your cursor just after the first opening curly brace `{`.
2. Use {{key:goto_matching_bracket}} to move to the matching closing brace.
3. Press it again to jump back.
4. Do the same with the other pair of curly braces.

```js

function Person(firstName, lastName, age, eyeColor) {
    this.firstName = firstName;
    this.lastName = lastName;
    this.age = age;
    this.eyeColor = eyeColor;
    this.changeName = function (name) {
        this.lastName = name;
    };
}

```

Next unit: `chapter_4_5.md`
