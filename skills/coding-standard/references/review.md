# Reviewing a change or auditing a repository

## Order of work

1. Run `scripts/check_code.py` on the diff or the folder. It finds what a machine can find.
2. Read the change against the twelve rules. The machine cannot see a missing tenant check or a value that should have been derived.
3. For an audit, measure before you judge: which files are loaded when the real workflows run, which endpoints answer, which packages are imported. Unused code is found by running, not by reading.
4. Report in the format below. Do not fix while reviewing unless asked.

## What to look for, per rule

| Rule | Look for |
|---|---|
| 1 | Identifiers or comments in another language; mixed languages in one file |
| 2 | Comments that restate, narrate or tell history; names and dates; commented-out code |
| 3 | Numbers and strings that should be derived or configured; a customer, place or id in a condition; an index without a length check; the same expression three times |
| 4 | Keys, tokens, passwords in code, config, URLs, logs, client bundles, test fixtures; one token for many jobs |
| 5 | An endpoint or query without a server-side user and tenant check; data access without an audit record; real personal data in tests |
| 6 | Empty `catch` or `except`; a default that hides a failure; outside calls without a timeout; input used before it is checked |
| 7 | Code behind a switch that is always off; an old copy next to a new one; a flag with a second meaning; a dependency nothing imports |
| 8 | Unpinned versions; a new package with an unclear licence or no history; scripts from a third-party domain |
| 9 | A change without a test; a pipe after a test command; a step that touches production from a laptop |
| 10 | A file that needs something outside the repository; product and tooling mixed; a file beyond a thousand lines |
| 11 | Mock data, stubs or placeholders in a production path; claims without a run behind them |
| 12 | A credential an agent could reach; a destructive command in an automated path |

## Report format

```markdown
# Code review: <what was reviewed>

## Verdict
<one sentence: ready, ready after the blocking items, or not ready>

## Blocking
| Rule | Where | Risk | Fix |
|---|---|---|---|
| 4 Secrets | src/api/client.js:12 | key readable by anyone with repository access | read from the environment, rotate the key |

## Should fix
<same table>

## Not verified
<what you could not run or measure, in plain words>
```

Severity: blocking is anything that leaks a secret, lets one user reach another's data, hides a failure, or would be found by a buyer's scanner. Everything else is "should fix". Keep "not verified" honest; an empty section must mean you checked everything.
