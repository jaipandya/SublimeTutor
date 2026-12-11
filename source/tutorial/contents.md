Contents
=========

Open any unit with Goto Anything ({{key:goto_anything}}) by typing its file
name, for example `chapter_2_1`.


1. Goto Anything - `chapter_1.md`
----------------------------------

1. Goto Anything - {{key:goto_anything}}
2. Goto Symbol - {{key:goto_symbol}} (`code/chapter_1.rb`)
3. Goto Line - {{key:goto_line}} (`code/chapter_1.rb`)


2. Editing text - `chapter_2.md`
---------------------------------

1.  Insert line before / after - {{key:add_line_before}} / {{key:add_line_after}}
2.  Delete word backward / forward - {{key:delete_word_back}} / {{key:delete_word_forward}}
3.  Delete to beginning / end of line - {{key:delete_to_bol}} / {{key:delete_to_eol}}
4.  Delete / cut a line - {{key:delete_line}} / {{key:cut}}
5.  Soft undo / redo - {{key:soft_undo}} / {{key:soft_redo}}
6.  Upper / lower case - {{key:upper_case}} / {{key:lower_case}}
7.  Join lines - {{key:join_lines}}
8.  Move a line up / down - {{key:swap_line_up}} / {{key:swap_line_down}}
9.  Sort lines - {{key:sort_lines}}
10. Duplicate a line - {{key:duplicate_line}}
11. Indent / unindent - {{key:indent}} / {{key:unindent}}
12. Toggle comment - {{key:toggle_comment}}
13. Close an HTML tag - {{key:close_tag}}
14. Wrap lines at the ruler - {{key:wrap_lines}}
15. Transpose - {{key:transpose}}
16. Paste from history - {{key:paste_from_history}}
17. Auto complete - `Tab`, {{key:auto_complete}}


3. Selection - `chapter_3.md`
------------------------------

1. Multiple cursors and selections - {{mouse:add_cursor}}
2. Column selection - {{key:column_select_up}} / {{key:column_select_down}}
3. Split a selection into lines - {{key:split_into_lines}}
4. Select a word and its other occurrences - {{key:find_under_expand}}
   * Quick skip - {{key:quick_skip}}
5. Select a line - {{key:expand_to_line}}
6. Expand selection to brackets - {{key:expand_to_brackets}}
7. Expand selection to indentation - {{palette:expand_to_indentation}}
8. Expand selection to scope - {{key:expand_to_scope}}
   * Expand selection - {{key:expand_smart}}


4. Navigation - `chapter_4.md`
-------------------------------

1. Goto Symbol in Project - {{key:goto_symbol_in_project}}
2. Goto Definition - {{key:goto_definition}}
3. Go to the beginning / end of a line - {{key:line_start}} / {{key:line_end}}
4. Go to the matching bracket - {{key:goto_matching_bracket}}
5. Jump back / forward - {{key:jump_back}} / {{key:jump_forward}}
6. Fold / unfold - {{key:fold}} / {{key:unfold}}
7. Goto Reference - {{key:goto_reference}}
8. Goto Anything operators - `@` symbol, `:` line, `#` word


5. Find / Replace - `chapter_5.md`
-----------------------------------

1. Find - {{key:find}}
   * Find next / previous - {{key:find_next}} / {{key:find_prev}}
   * Find all - {{key:find_all}} (while the Find panel is open)
   * Use selection for find - {{key:use_selection_for_find}}
2. Incremental find - {{key:incremental_find}}
   * Incremental find backward - {{key:incremental_find_reverse}}
3. Replace panel - {{key:replace_panel}}
   * Replace next - {{key:replace_next}}
   * Replace all - {{key:replace_all}} (while the Replace panel is open)
   * Use selection for replace - {{key:use_selection_for_replace}}
4. Quick find - {{key:quick_find}}
   * Quick find previous - {{key:quick_find_prev}}
   * Quick find all - {{key:quick_find_all}}
5. Find in Files - {{key:find_in_files}}
   * Next / previous result - {{key:next_result}} / {{key:prev_result}}


6. Tabs, splits and layouts - `chapter_6.md`
---------------------------------------------

1. Switching tabs - {{key:next_tab}} / {{key:prev_tab}}
   * Reopen the last closed tab - {{key:reopen_closed_tab}}
2. Tab multi-select - `{{var:primary}}` + click a tab
3. Split view - {{menu:split_view}}
   * Two columns / single group - {{key:layout_two_columns}} / {{key:layout_single}}


7. Tracking your changes - `chapter_7.md`
------------------------------------------

1. Next / previous change - {{key:next_modification}} / {{key:prev_modification}}
2. Inline diff - {{key:toggle_inline_diff}}
   * Revert a change - {{key:revert_hunk}}


8. Other commands - `chapter_8.md`
-----------------------------------

{% if osx %}
1. Settings - {{key:settings}}
{% else %}
1. Settings - {{menu:settings}}
{% endif %}
2. Python console - {{key:console}}
3. Command palette - {{key:command_palette}}
4. Package Control - {{palette:install_package_control}}
