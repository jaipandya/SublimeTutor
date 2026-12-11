Goto Reference
===============

Goto Definition takes you to where a symbol is defined. Sublime Text 4 can
also take you to the places where it is used.

* Goto Reference - {{key:goto_reference}}
{% if osx %}
  (or {{key:goto_reference_alt}})
{% endif %}

If a symbol is used in more than one place, Sublime Text shows a list, and
the selected place is previewed as you move through it. If it is used in just
one place, Sublime Text goes straight there.


Exercise
---------

1. Open `chapter_4_7.js`, a small JavaScript file written for this unit, with
   {{key:goto_anything}}.
2. Put your cursor on the function name `greet` in `function greet(name)`.
3. Press {{key:goto_reference}}. Sublime Text lists the two places where
   `greet` is called, in `welcome` and in `farewell`.
4. Move through the list to preview each place, then press `{{var:enter}}`
   to go to one of them.
5. Use jump back ({{key:jump_back}}) to return to the definition.
6. Now try the same with `welcome`, which is called only once, and with
   Goto Definition ({{key:goto_definition}}) on one of the calls to `greet`.

Note that not every language supports references. They work in JavaScript,
for example, but Ruby does not record them, so the Ruby file from the first
module only supports Goto Definition.

Next unit: `chapter_4_8.md`
