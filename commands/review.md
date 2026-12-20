---
description: Review the current changes, or a path you name, against the coding standard and report findings by rule
argument-hint: [path]
allowed-tools: [Read, Glob, Grep, Bash]
---

Review code against the coding standard.

1. Load the `coding-standard` skill and read its `references/review.md`.
2. Target: `$ARGUMENTS` if given, otherwise the changes since the last commit.
3. Run the scanner on the target: for a path, `python "${CLAUDE_PLUGIN_ROOT}/skills/coding-standard/scripts/check_code.py" <path>`; for current changes, add `--changed`.
4. Read the code against the twelve rules. The scanner cannot see a missing access check, a value that should be derived, or dead code.
5. Report in the format of `references/review.md`: verdict, blocking, should fix, not verified. Do not change any file.
