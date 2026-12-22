# Coding standard for Claude

A standard that Claude and its agents follow whenever they write, change or review code, so that the product can be sold, audited or handed over on any day without a cleanup first.

It exists because of what the research behind it found: companies lose deals, money and sometimes themselves over the same few things. Dead code that was never removed. A value that was hardcoded. A secret in the wrong place. A check that ran only in the browser. A change nobody proved.

## What is in the package

| Part | What it does |
|---|---|
| `skills/coding-standard/SKILL.md` | Twelve rules and a short check before work is called done |
| `skills/coding-standard/references/cases.md` | Over fifty real cases with what was wrong and what it cost, with sources |
| `skills/coding-standard/references/standards-map.md` | What ISO 27001, ISO 5055, SOC 2, HIPAA, PCI DSS, OWASP, GDPR and EU law ask of the code |
| `skills/coding-standard/references/agents.md` | How to restrain an agent that acts on its own |
| `skills/coding-standard/references/examples.md` | Before and after, per rule |
| `skills/coding-standard/references/review.md` | How to review a change, with a fixed report format |
| `skills/coding-standard/references/sale-readiness.md` | What must exist in a repository before a buyer looks |
| `skills/coding-standard/references/why-sales-fail.md` | Why software sales broke at large companies, what a finding costs, and what to have ready |
| `skills/coding-standard/scripts/sale_check.py` | Looks at a whole repository the way a buyer does: what stops a deal, what costs price, what costs trust |
| `skills/coding-standard/scripts/check_code.py` | A scanner without dependencies; needs Python 3.9 or newer |
| `hooks/hooks.json` | Runs the scanner on the changed lines after every edit |
| `commands/review.md` | `/coding-standard:review` to review current changes or a path |
| `commands/sale.md` | `/coding-standard:sale` to see what a buyer would find |

## The twelve rules in short

1. English everywhere in the code.
2. Comments say why, in one breath.
3. Nothing hardcoded that can be derived, configured or named.
4. Secrets never touch the repository, the client, a URL or a log.
5. The server decides who may do what.
6. Fail closed, and say so.
7. Dead code is deleted in the same change.
8. Every dependency is a decision.
9. A change is not done until it is proven.
10. The repository builds itself.
11. Say what is true about the work.
12. Agents work with less power than people.

## Install

Pick the one that fits how you work.

**A. As a Claude Code plugin (skill, hook and command together)**

```
/plugin marketplace add jeremy-data-ai/claude-coding-standard
/plugin install coding-standard@anyway-works
```

A local copy works the same way: give the path of the folder instead of the repository.

To try it for one session without installing: `claude --plugin-dir <path to this folder>`.

**B. Only the skill, for one person**

Copy `skills/coding-standard` to `~/.claude/skills/coding-standard`.

**C. Only the skill, for a whole repository**

Copy `skills/coding-standard` to `.claude/skills/coding-standard` in the repository and commit it. Everyone who opens the repository with Claude Code gets it.

**D. In the Claude app (claude.ai or desktop)**

Upload `dist/coding-standard.skill` where you manage your skills. The app runs no hooks; the skill and its references still apply.

## Make it stick

A skill is advice until the harness enforces it. Three additions do that.

**1. Tell every session** by adding this to the `CLAUDE.md` of the repository or of your home folder:

```markdown
## Code
- For any code you write, change or review, follow the `coding-standard` skill. Load it before the first edit.
- Before you say done: run its checker on what you changed, run the tests, read the real exit code, and say plainly what you did not verify.
```

**2. Check every commit** with a git hook. Save as `.git/hooks/pre-commit` and make it executable:

```sh
#!/bin/sh
exec python .claude/skills/coding-standard/scripts/check_code.py --staged
```

**3. Check every pull request** in the pipeline. For GitHub Actions:

```yaml
- uses: actions/setup-python@<pin to a commit>
  with: { python-version: "3.12" }
- run: python .claude/skills/coding-standard/scripts/check_code.py --changed .
```

Pin the action to a commit hash; rule 8 applies to the pipeline too.

## The scanner

```
python check_code.py <files or folders>             scan everything given
python check_code.py <files or folders> --changed   only lines changed since the last commit
python check_code.py --staged                       only staged lines
python check_code.py <files or folders> --json      machine-readable
```

It exits 1 on a secret in code, a credential in a URL or a swallowed error. Everything else is listed for a person or an agent to judge. In an existing codebase start with `--changed`: it holds new work to the standard without drowning you in old findings.

What it cannot see, and a review must: a missing access check per user and tenant, a value that should have been derived, dead code, licences. The comment-language check recognises Dutch; other languages are not detected.

## Could you sell it today?

```
python sale_check.py <repository>          what a buyer's reviewer would find
python sale_check.py <repository> --json   the same as data
```

It reads the repository and its full history and sorts what it finds: STOPS a deal, PRICE lowers it, TIDY costs trust. It never prints a secret, changes nothing, and ends with what it cannot see: signed rights, contracts, figures, a tested restore. Those stay yours to prove. Licences are read from `package-lock.json` only.

Skype was sold without its core code. Frank was sold on users who did not exist. Autonomy lost a court case over numbers that, told honestly, would have cost a tenth of the price. `why-sales-fail.md` sorts these cases into seven causes, with the evidence that prevents each.

## Adapting it

The rules are meant to be read and changed. If your team decides differently on a point, edit `SKILL.md` and keep the reason next to the rule. The constants at the top of `check_code.py` (file size, shown findings, the words that mark history in a comment) are named so they can be tuned.

## What this is not

Following the standard does not make a product compliant with a law or a certification by itself. It gives an auditor and a buyer what they look for in the code; the organisational side (policies, contracts, training) stays yours.

The case descriptions and figures in the reference files summarise public sources that are listed with them. Check the original source before you rely on a number.

## Licence

MIT, see `LICENSE`. Use it, change it and pass it on. Improvements are welcome as an issue or a pull request.
