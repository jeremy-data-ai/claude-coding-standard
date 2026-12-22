# Ready to sell on any day

What must be true of a product, beyond single files, so that a buyer, an investor or an auditor finds nothing that delays the deal or lowers the price. Buyers sort findings in three bins: fix before closing, fix in the first year, accept. Everything here keeps you out of the first bin. Run `scripts/sale_check.py` for the part a machine can see; `why-sales-fail.md` has the cases behind this list.

## Ownership
- One legal entity owns all the code. Every person who wrote any of it signed a written assignment. Under Dutch law copyright moves only by deed, and since 2026 the agreement itself must be in writing.
- Where AI wrote code, the human decisions are on record: design notes, commit messages that say why, review comments. Code a tool wrote alone may not be protected by copyright; the record of human choices and the secrecy of the repository are what remain.
- The repository is private, the list of who can read it is short and reviewed.

## What is inside
- An SBOM per release with every component, version, origin and licence.
- No copyleft component in what ships to customers, or a written decision that says why it is safe.
- No component with a known high-risk vulnerability, no runtime past its end of support.
- For every data source: where it comes from and what the licence allows. Text or figures from a paid standard in the repository need written permission from the publisher.

## How it is built and changed
- Anyone can build, test and run the product from the repository with the written steps.
- Every change goes through a reviewed request with a green pipeline. Nobody pushes to the main branch.
- The pipeline runs tests, a secret scan, static analysis and a dependency scan, and blocks on failure.
- Releases are automated, staged and reversible. No release depends on one person's laptop.
- Versions are pinned. A build today equals a build next month.
- Every outside service is replaceable or has a written plan for the day it stops, AI models included.

## How it runs
- Development, test and production are separate, each with its own credentials.
- Backups exist and a restore was tested, with a date.
- Logs answer who did what. Alerts reach a person, and that was proven.
- A second factor on every admin path. One customer cannot reach another's data, and a test proves it.
- An incident log exists, even if it is short.
- All data of one customer can be exported in a common format and erased in full, and both were tested. EU law asks this of online software.
- The load at which it breaks is known, as a multiple of today's.

## What is written down
- An architecture page that matches what runs.
- The data model and the API.
- A runbook for the five things that go wrong.
- A debt list, written by the team, with a rough size per item. A buyer trusts a team that knows its debt.
- This coding standard, and evidence that it is enforced.

## What is not there
- Dead code above a few percent. Measure it by running the real workflows with coverage, then delete and run again.
- Secrets anywhere in the history of the repository.
- Files, data or steps that live only on a server.
- Accounts, domains or contracts in a private person's name.

## Measure, do not estimate
A claim in a data room is worth what can be reproduced. For "what is used": run the real workflows against a copy with line measurement on, delete what never loaded, run again. For "it is secure": a scan report and a penetration test with dates. For "it is tested": the pipeline's own results. For customers and revenue: the query, its date and a sample the buyer can check.
