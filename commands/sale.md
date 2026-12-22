---
description: See what a buyer would find in this repository, and what to fix first
argument-hint: [repository]
allowed-tools: [Read, Glob, Grep, Bash]
---

Look at a repository the way a buyer's reviewer does.

1. Load the `coding-standard` skill and read its `references/why-sales-fail.md` and `references/sale-readiness.md`.
2. Target: `$ARGUMENTS` if given, otherwise the current repository.
3. Run `python "${CLAUDE_PLUGIN_ROOT}/skills/coding-standard/scripts/sale_check.py" <target>`.
4. Judge each finding in the code itself; the script can be wrong about an example or a generated file.
5. Report: what stops a deal, what costs price, what costs trust, each with the fix and its rough size. Then the list the script cannot see, as open questions for the owner. Never call an open question passed, and never show the value of a secret. Do not change any file.
