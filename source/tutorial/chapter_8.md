Other commands
===============

This is the last module of the course. By now you should have a good
understanding of the features of Sublime Text. There are a few more
frequently used things to know about: the settings, the Python console, the
command palette and Package Control.


Sublime Text settings
======================

{% if osx %}
* Settings - {{key:settings}}
{% else %}
* Settings - {{menu:settings}}
{% endif %}
* From the command palette - {{palette:settings}}

This opens a new window with two settings files side by side. On the left
are the default settings, with a comment explaining each of them. On the
right are your own settings, which override the defaults. Both are JSON
files. Never edit the default settings; copy the line you want to change to
your own settings instead.


Exercise
---------

Open the settings and add the key value pair given below to your own
settings, on the right, inside the outer curly braces:

```json

"spell_check": true

```

Save the file. This turns on spell checking in every file. Come back here
and type a misspelled word: it gets a red underline.

Tip: {{key:toggle_spell_check}} turns spell checking on and off for the
current file only, without changing your settings.

Remove the line again if you don't want spell checking everywhere.


Key bindings
=============

Every shortcut in this tutorial is a key binding, and you can add your own or
change the existing ones. The command palette entry
{{palette:key_bindings}} opens your key bindings file next to the default one, just like the
settings.

For example, unit 3.7 taught you a command without a shortcut. This line,
added to your key bindings file inside the square brackets, gives it one:

```json

{ "keys": ["ctrl+alt+i"], "command": "expand_selection", "args": {"to": "indentation"} },

```


Python console
===============

If you want to play around with the Sublime Text API, or see the log messages
of the commands you run, this is where you want to go.

* Show the console - {{key:console}}

The backtick key (`` ` ``) is usually just below `Esc`, on the same key as
the tilde (`~`).


Exercise
---------

To see the commands that run when you press a shortcut or choose a menu item,
do the following.

1. Open the Python console with {{key:console}}.
2. Type `sublime.log_commands(True)` in the input box and press
   `{{var:enter}}`.
3. Now, whatever you do, Sublime Text prints the name of the command in the
   console.
4. When you want to switch this off, type `sublime.log_commands(False)` in
   the input box and press `{{var:enter}}`.
5. Press {{key:console}} again to hide the console.


Command palette
================

This is a frequently visited place for advanced users of Sublime Text. It
lists the commands that come with Sublime Text, as well as the commands added
by packages. Most commands in the menus are here too, so it is a great way to
find a command when you don't remember its shortcut.

* Command palette - {{key:command_palette}}


Exercise
---------

If you haven't seen it yet, there is a command for Sublime Tutor there.

1. Press {{key:command_palette}} to open the command palette.
2. Type `Sublime Tutor`.
3. Select {{palette:sublime_tutor}}.

Spend some time looking through the commands listed there and feel free to
play with them.


Package Control
================

Package Control is the package manager for Sublime Text. It lets you find and
install thousands of packages, including Sublime Tutor itself. If you don't
have it yet, open the command palette and choose
{{palette:install_package_control}}. After that, the command palette entry
`Package Control: Install Package` lets you search for packages to install.


Conclusion
===========

Congratulations! This concludes the course. You spent hours with Sublime
Tutor, learning new features and shortcuts of Sublime Text. I hope you had a
good experience going through the course, and that it makes you more
productive the next time you use Sublime Text.

From here, I recommend that you practice all these shortcuts as much as
possible. Print out a good Sublime Text cheat sheet, or the contents of this
tutorial (`contents.md`), and keep it with you while working.

To learn about all the features in detail, read the official Sublime Text
documentation at https://www.sublimetext.com/docs/ and the community
documentation at https://docs.sublimetext.io/.

If you have questions, suggestions or feedback, please send them to me at
hello@jai.im.

I wish you all the best on your journey with Sublime Text.
