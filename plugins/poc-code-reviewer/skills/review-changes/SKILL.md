---
name: review-changes
description: Review the current git changes with the reviewer agent. Use when the user asks for a review of their uncommitted work or their branch.
argument-hint: "[base-ref]"
---

# Review changes

Base ref, if given: $ARGUMENTS

1. Choose the diff:
   - With a base ref: `git diff <base-ref>...HEAD`.
   - Otherwise, uncommitted work: `git diff HEAD`, plus untracked files from `git status --short`.
   - If there is no uncommitted work, compare the branch with the default branch.
2. If the diff is empty, say so and stop.
3. Start the `poc-code-reviewer:reviewer` agent. Tell it exactly which diff command to run and what the change is meant to do. If that agent is not available, do the review yourself.
4. Check each finding against the code, drop any that do not hold, and give the user the rest, most severe first. Do not fix anything unless asked.
