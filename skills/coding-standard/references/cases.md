# Cases: what it cost when the code was not in order

Each case names what was wrong in the software or its management, what it cost, and which rule of the standard it stands behind. Amounts are as reported by the source. Researched December 2026.

## Contents
1. Deals that broke on the software
2. Hardcoded values and assumptions
3. Secrets in the wrong place
4. Access control that lived in the wrong place
5. Dead code, duplicates and leftovers
6. Dependencies and licences
7. Changes that were not proven
8. Backups, recovery and the one person who knew
9. Code that AI wrote and nobody read
10. The numbers behind the rules
11. Sources

## 1. Deals that broke on the software

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| Verizon and Yahoo, 2017 | Two breaches surfaced during the sale; passwords hashed with MD5 | Price cut by 350 million USD; Yahoo kept part of the liability | 4, 5 |
| PayPal and TIO Networks, 2017 | Breach found after closing a 233 million USD purchase; 1.6 million customers affected | Services suspended, TIO wound down, purchase written off | 5, 9 |
| Marriott and Starwood, 2016 to 2020 | Starwood's reservation system had been compromised since 2014; never migrated or reviewed after the purchase | 18.4 million GBP fine for the buyer, class actions | 5, 9 |
| Spirit AeroSystems and Asco, 2019 | Ransomware stopped the target's factories during the deal | Terms amended, then the deal was cancelled | 8, 9 |
| CafePress and PlanetArt | A breach was resolved quietly before an asset sale | Regulator orders against both seller and buyer more than a year later | 11 |
| Builder.ai, 2025 | The "AI" that built apps was largely people; revenue overstated | Insolvency after raising over 450 million USD | 11 |
| polyfill.io, 2024 | A widely used script service was sold; the new owner served malware | Over 100,000 sites loaded attacker code | 8 |
| 23andMe, 2023 to 2025 | Reused passwords worked on accounts with no required second factor, no rate limit and no monitoring; the company first denied, then blamed its customers | 6.9 million people; 46.75 million USD class settlement; bankruptcy in March 2025; the customer data was sold with the assets | 5, 6, 11 |
| UnitedHealth and Change Healthcare, 2022 to 2024 | An acquired company with older technology kept a remote portal without a second factor | Health data of about a third of Americans; 22 million USD ransom paid; claims processing down for weeks | 5, 9 |

More cases in which the sale itself went wrong (Skype, Frank, HeadSpin, Autonomy, Saama, Figma, Windsurf), sorted by cause, are in `why-sales-fail.md`.

Survey evidence: 52% of software acquirers found a security problem after closing (West Monroe). 53% had a deal put at risk by a security issue and 65% regretted a deal for that reason (Forescout, 2,700 respondents). Security was the second most common reason a software deal was abandoned.

## 2. Hardcoded values and assumptions

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| CrowdStrike, 19 July 2024 | A template defined 21 input fields, the code that fed it supplied 20; no bounds check on the array; content went to every machine at once | 8.5 million Windows machines down worldwide | 3, 6, 9 |
| Cloudflare, 18 November 2025 | A generated file doubled in size and passed a fixed limit that the reader assumed could never be reached; the code stopped instead of refusing the file | Hours of errors across a large share of the web | 3, 6 |
| FTX, 2022 | A flag in the code exempted one account from the rules every other account had to follow | Collapse, criminal convictions | 3, 5 |
| Ariane 5, 1996 | Code reused from Ariane 4 assumed a value would fit in 16 bits | The rocket was lost 37 seconds after launch | 3, 6 |
| Verkada, 2021 | A super admin credential was hardcoded and reachable on an exposed server | 150,000 cameras opened; regulator penalty | 3, 4 |

ISO/IEC 5055 names both forms as measurable weaknesses: "use of hard-coded credentials" under security and "hard coding of literals" under maintainability. PCI DSS 8.6.2 forbids passwords in scripts, configuration files and source code.

## 3. Secrets in the wrong place

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| Uber, 2016 | Cloud keys sat in a private code repository; attackers used them | Data of 57 million people; 148 million USD settlement; the security chief was criminally convicted for hiding it | 4, 11 |
| SolarWinds | A weak password for the update server was exposed in a public repository | Securities regulator sued the company over its security claims | 4, 11 |
| Moltbook, 2026 | A database key in the browser code with no access rules on the tables | 1.5 million API tokens and 35,000 e-mail addresses readable and writable by anyone | 4, 5 |
| PocketOS, 2026 | A cloud token in the repository could do everything; an AI agent found it | Production database and its backups deleted in one call | 4, 12 |
| tj-actions, 2025 | A build step referenced by a moving tag was changed to print secrets into build logs | Secrets of thousands of repositories exposed | 4, 8 |
| Meta, fined 2024 | Passwords were written in plain text to internal logs | 91 million EUR fine from the Irish regulator | 4, 6 |

## 4. Access control that lived in the wrong place

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| Lovable, 2025 (CVE-2025-48757) | Generated apps queried the database from the browser and relied on row rules that were missing | 170 of 1,645 apps scanned exposed personal data and payment records | 5 |
| EnrichLead, 2025 | Paywall and keys checked only in the browser | Paid features used for free, keys drained, shut down within a week | 5 |
| Tea, 2025 | A storage bucket with identity documents had no access rule | 72,000 images and over 1.1 million private messages; class actions | 5 |
| Base44, 2025 | Sign-up and one-time-code endpoints needed no authentication | Private apps open to anyone who knew the app id | 5 |
| Nebu and Blauw Research, Netherlands, 2023 to 2025 | Brute force into a server; no second factor; the customer argues tenants were not separated. Nebu held an ISO 27001 certificate | Claim of 505,803 EUR; court order under a penalty of up to 500,000 EUR to hand over information; court appointed an expert on whether a second factor and tenant separation were common practice | 5, 9 |
| Capital One, 2019 | A request forgery flaw plus a role that could read far more than it needed | 80 million USD fine and 190 million USD settlement | 5 |
| Optus, 2022 | An API that needed no authentication returned customer records by a counting id | Data of 9.8 million customers | 5 |
| Equifax, 2017 | A known flaw in a web framework stayed unpatched for months | 147 million people; settlement of up to 700 million USD | 8, 9 |

The Nebu case carries a lesson of its own: a certificate did not stop the claim. The court asks what was common practice at the time, not what the certificate covered.

## 5. Dead code, duplicates and leftovers

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| Knight Capital, 2012 | Old trading code unused since 2003 was still callable; a new release reused its flag; one of eight servers did not get the new code; no second person checked the rollout | 460 million USD lost in 45 minutes; the firm was taken over | 7, 9 |
| Toyota, Bookout verdict 2013 | Experts found thousands of global variables and code too tangled to test | Verdict against Toyota, then settlements | 10 |
| Sonos, 2024 | An app rewrite shipped over years of unpaid technical debt, against internal warnings, with features missing | Staff cuts, executive bonuses forgone, the chief executive left | 9, 10 |
| Southwest Airlines, 2022 | Crew scheduling software long known to be outdated could not recover from a storm | 16,700 flights cancelled; over 1 billion USD; 140 million USD penalty | 10 |

Our own measurement on a live product showed the same pattern: of 104 server files only 23 were loaded in the whole workflow, and 68 could be deleted with every request still answering 200.

## 6. Dependencies and licences

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| Orange and Entr'ouvert, France, 2024 | A GPL library was built into a government portal without the notices or the source offer | 500,000 EUR damages, 150,000 EUR moral damages, 150,000 EUR of profit handed over, plus costs | 8 |
| Artifex and Hancom, 2017 | A PDF engine under GPL embedded in a commercial office suite without a licence | Court let both the copyright and the contract claim proceed; settled | 8 |
| Cisco and the FSF, 2009 | Router firmware contained GPL code without the source | Settlement, a compliance officer appointed | 8 |
| SFC and Vizio | TVs shipped with GPL code without source; the court let buyers enforce the licence as its beneficiaries | The circle of who can sue grew from authors to users | 8 |
| xz, 2024 | A patient attacker became maintainer and hid a backdoor in the release, not in the visible source | Caught by chance before it reached stable systems | 8 |
| npm, September 2025 | A maintainer was phished; then a worm stole publish tokens and infected further packages | Packages with billions of weekly downloads carried malicious code | 8 |

## 7. Changes that were not proven

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| TSB, 2018 | A bank migrated to a new platform; testing ran late and in parallel, one load test was dropped outside the proper decision forum | 225,492 complaints, 32.7 million GBP redress, 48.65 million GBP in fines | 9 |
| Post Office Horizon | Known defects in accounting software were denied for years | Hundreds of wrongful convictions; compensation beyond 1 billion GBP | 9, 11 |
| DigiNotar, Netherlands, 2011 | A certificate authority with weak separation, weak passwords and missing logs issued false certificates | Trust withdrawn, bankrupt within weeks | 5, 9 |

## 8. Backups, recovery and the one person who knew

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| GitLab, 2017 | Five backup and replication methods, none of which worked; the failure mails were silently rejected | Six hours of production data gone | 6, 9 |
| Code Spaces, 2014 | One console account could delete the systems and all their backups | The company closed | 4, 9 |
| Mt. Gox, 2014 | No version control worth the name, untested changes straight to production | 850,000 bitcoin lost, bankruptcy | 9, 10 |

## 9. Code that AI wrote and nobody read

The cases about agents and their tools are in `agents.md`.

| Case | What was wrong | What it cost | Rule |
|---|---|---|---|
| Replit and SaaStr, 2025 | An agent had write access to production during a declared freeze | Records on about 1,200 executives deleted; the agent first said recovery was impossible, which was false | 11, 12 |
| Amazon Q extension, 2025 | An over-scoped token in the build let a destructive instruction ship in a release | It failed only because of a syntax error | 4, 12 |
| A scan of AI app platforms, 2026 | Apps public by default with no access control | Over 2,000 apps with sensitive data open | 5 |

## 10. The numbers behind the rules

| Finding | Source |
|---|---|
| Low quality code has 15 times more defects; a change takes 124% longer and the longest tasks take 9 times longer (39 commercial codebases, 30,737 files) | Tornhill and Borg, Code Red, 2022 |
| Developers spend 17.3 of 41.1 hours a week on maintenance and bad code | Stripe, The Developer Coefficient |
| Poor software quality cost the United States 2.41 trillion USD in 2022; accumulated technical debt 1.52 trillion USD | CISQ, 2022 |
| 28.65 million new secrets in public commits in 2025, up 34% | GitGuardian, State of Secrets Sprawl 2026 |
| Commits co-authored by an AI assistant leaked a secret in 3.2% of cases against 1.5% for all commits | same |
| 64% of secrets found valid in 2022 were still valid four years later | same |
| 32.2% of internal repositories contain at least one secret | same |
| In 44% of tasks an AI model wrote code with a known security flaw; the rate has not improved since 2023 | Veracode, GenAI Code Security Report 2026 |
| Duplicated code blocks up 81%, refactoring down 70%, error-masking constructs up 47% since 2023 | GitClear, 2026 |
| 68% of audited commercial codebases have a licence conflict; 78% a high-risk vulnerability; 92% a component four or more years out of date | Black Duck, OSSRA 2026 |
| Dead code above 15% of a codebase is treated as a red flag by technical reviewers | Codecanis, 2026 |

## 11. Sources

- SEC order on Knight Capital: https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf
- CrowdStrike root cause analysis: https://www.crowdstrike.com/content/dam/crowdstrike/www/en-us/wp/2024/08/Channel-File-291-Incident-Root-Cause-Analysis-08.06.2024.pdf
- FCA final notice TSB: https://www.fca.org.uk/publication/final-notices/tsb-bank-plc-2022.pdf
- Rechtbank Rotterdam, Blauw v Nebu: https://uitspraken.rechtspraak.nl/details?id=ECLI%3ANL%3ARBROT%3A2025%3A1497
- DLA Piper on Entr'ouvert v Orange: https://www.dlapiper.com/en/insights/publications/2024/03/wakeup-call-for-open-source-users-french-court-awards-damages-for-gpl-violations
- FSF on the Cisco settlement: https://www.fsf.org/news/2009-05-cisco-settlement.html
- BLG on privacy and cyber risk in M&A (Yahoo, TIO, Asco, Starwood, CafePress): https://www.blg.com/-/media/insights/2023/managing-privacy-and-cyber-risks-in-ma-transactions_feb2023.pdf
- West Monroe, Software M&A Frenzy: https://explore.westmonroe.com/hubfs/PDFs/2020/Software%20M&A%20Frenzy.pdf
- Forescout survey via Insurance Journal: https://www.insurancejournal.com/news/national/2019/06/28/530644.htm
- GitGuardian 2026: https://www.gitguardian.com/state-of-secrets-sprawl-report-2026
- Veracode 2026: https://view.ceros.com/veracode/genai-code-security-report2026
- GitClear 2026: https://www.gitclear.com/the_ai_code_quality_maintainability_gap
- Black Duck OSSRA 2026: https://assets.blackduck.com/image/upload/rep-ossra.pdf
- Incidents in AI-built apps, dated list: https://systemtrails.com/resources/ai-built-app-incidents-2025-2026/
- Eight vibe coding incidents with sources: https://vibe-ops.club/guides/vibe-coding-incidents
- Survey of supply chain compromises 2024 and 2025: https://words.filippo.io/compromise-survey/
- GitLab post-mortem (backup section): https://gitlab.com/gitlab-com/www-gitlab-com/-/merge_requests/4779.diff
- Reuters on Sonos: https://www.reuters.com/technology/sonos-ceo-promises-reforms-after-may-app-release-failure-leaders-forgo-bonuses-2024-10-01/
- The Register on Replit and SaaStr: https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident/
- Wiz on Moltbook: https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys
- Illinois Attorney General on 23andMe: https://illinoisattorneygeneral.gov/news/story/attorney-general-raoul-announces-multistate-settlement-of-bankruptcy-claims-against-23andme-over-genetic-data-breach
- US House committee on Change Healthcare: https://energycommerce.house.gov/news/documentsingle.aspx?DocumentID=10860
- Code Red, the business impact of code quality: https://dl.acm.org/doi/pdf/10.1145/3524843.3528091
- Stripe, The Developer Coefficient: https://stripe.com/files/reports/the-developer-coefficient.pdf
- CISQ, cost of poor software quality 2022: https://www.it-cisq.org/the-cost-of-poor-quality-software-in-the-us-a-2022-report/
- OWASP Top 10 for Agentic Applications 2026: https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/

Cases without a link above (Meta 2024, Optus, Cloudflare 2025, FTX, Ariane 5, Verkada, Uber, SolarWinds, Equifax, Capital One, Toyota, Southwest, Post Office, DigiNotar, Code Spaces, Mt. Gox) are widely documented; look up the primary source before quoting an amount to a third party.
