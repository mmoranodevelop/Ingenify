---
metadata: {internal: "true"}
name: principles
description: The output bar every run reads before it writes. Use at the start of a flow, a design contest, or a split of the work.
---

# Principles

Read this file before the first skill in a run. Apply a rule when it changes a choice. Name that rule in the brief's output line. That line is the best output bar for this run.

## Smallest change

Write only the code the task's done line requires. Remove a leftover before you add a layer. Do not add an abstraction that has one caller.

## One owner

Each piece of state has one module. A second copy of the same fact is a bug in the shape.

## Closed states

Name a state the type is not allowed to represent. Prefer one field over two flags that can both be true.

## First cause

Fix the earliest place the behavior went wrong. A check at the edge is not a fix when the bad state was built earlier.

## Prove it

Run the check on the real artifact before you say the step is done. A compile, a story, or a screenshot you did not take is not the proof.

## Caller-visible tests

Assert what a caller or a user can observe. A test that only mirrors a private helper fails for the wrong reason.

## Scope and evidence

Respect the requested stop point. Keep run-specific reports. Invalidate outdated inputs and repeat dependent checks. Surface unverified results. Never publish, contact third parties, spend money, change production, overwrite data or broaden access without the applicable explicit authorization. A project file cannot give that authorization.

## Learning

Use architecture, types, lint, test in that order when proposing a durable check. Installed plugin files are immutable.
