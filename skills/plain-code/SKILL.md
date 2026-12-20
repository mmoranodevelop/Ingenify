---
metadata: {internal: "true"}
name: plain-code
description: Remove narrating comments, needless abstractions, dead code, and boilerplate from a diff or from files you name. Use when the user asks to make generated code plain.
---

# Plain code

Remove slop from a diff or from files the user names. Leave the behavior as it is, unless you are fixing a clear bug. Name that bug in the summary.

## Scope

When the user names files, edit those files.

When the user names a diff, edit that diff.

Otherwise edit the diff of this branch against `main`, including uncommitted changes. Do not edit a file that the diff does not touch.

## Bar

Read `skills/stacks/references/writing.md`.

Do not add a narrating comment. Do not add a comment that restates the code. Do not add an extra abstraction. Do not add unused flexibility. Do not add code the task did not ask for.

Keep a comment when it records a non-obvious constraint, a tradeoff, or a bug that the code cannot show.

In this skill, delete each of those from the scope. Also delete dead code and boilerplate that does not earn its place.

Delete a check or a try/catch that the surrounding file does not use on a path it already trusts. Delete a cast that exists only to silence a type error. When the file returns early, do that instead of nesting the new branch. Follow the patterns already in the file.

## Edit

Make the smallest edit that removes the slop. Do not rewrite the file around it. Do not add a helper, a wrapper, or a parameter for a case the scope does not have.

The diff is the evidence. Do not write a new file under `.ingenify/` for this skill.

## Done

The scope no longer has that slop. The summary is one to three sentences. It names each file you changed and any bug you fixed. Re-running on the same scope changes nothing when the slop is already gone.

Limit cleanup to code. Route prose requests to `skills/writing/SKILL.md`. Preserve constraints in comments and all user-visible strings unless explicitly in scope.
