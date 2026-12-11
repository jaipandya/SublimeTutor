# encoding: UTF-8
# If you followed the instructions from chapter 1 of this tutorial correctly,
# you have reached here. That means you have successfully used the Goto
# Anything command.

# There are a couple of cousins of the Goto Anything command that we are
# going to try out in this unit.

# Goto Symbol
# ============
#
# 1. Press {{key:goto_symbol}} to get a list of symbols in the current file
# 2. Type `F` to filter the class definition from the list of symbols
# 3. Press `{{var:enter}}` to go to the `Foo` class
# 4. Rename the class from `Foo` to `Bar` (`Foo` is already selected)
# 5. Now press {{key:goto_symbol}} again and go to the definition of `bar1`
# 6. Rename the method from `bar1` to `bar_1`
# 7. Now press {{key:goto_symbol}} again and go to the definition of `bar2`
# 8. Rename the method from `bar2` to `bar_2`

class Foo
  def bar1
    p "bar1"
  end

  def bar2
    p "bar2"
  end
end

# Goto Line
# ==========
#
# 1. {{key:goto_line}} opens the Goto Line panel
# 2. Type the number `23` and press `{{var:enter}}` to reach the line with "bar1"
# 3. Now change the quoted word to `bar_1`
# 4. Press {{key:goto_line}} again, type `27` and press `{{var:enter}}`
# 5. Now change the quoted word to `bar_2`
# 6. When you are done with all the changes, press {{key:undo}} several
#    times to get back to the original text. We will use it again later in
#    this tutorial.
#
# Tip: Goto Symbol and Goto Line are part of Goto Anything. Press
# {{key:goto_anything}} and type `@` to list symbols, or `:` followed by a
# number to go to a line. You will learn more about this in module 4.


# Move to the next chapter
# -------------------------
#
# 1. Press {{key:goto_anything}} to open the Goto Anything panel
# 2. Type `chapter_2.md` and press `{{var:enter}}` to reach the second chapter
#    of this tutorial

# Shortcuts under your belt
# --------------------------
# 1. Goto Anything - {{key:goto_anything}}
{% if osx %}
#    (or {{key:goto_anything_alt}})
{% endif %}
# 2. Goto Symbol - {{key:goto_symbol}}
# 3. Goto Line - {{key:goto_line}}
