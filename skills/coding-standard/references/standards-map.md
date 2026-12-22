# What the standards ask of the code

None of these standards certify code. They certify that an organisation controls how code is made and run. What an auditor or buyer can check in a repository is below, per standard, with the rule of our standard that covers it. Stated as of December 2026; check the current text before promising compliance to a customer.

## Contents
1. ISO/IEC 27001:2022
2. ISO/IEC 5055 and ISO/IEC 25010
3. SOC 2
4. HIPAA
5. PCI DSS 4.0.1
6. OWASP Top 10:2025 and ASVS
7. GDPR
8. Dutch norms: NEN 7510 and BIO
9. EU product law: Cyber Resilience Act, product liability, AI Act
10. Open source: ISO/IEC 5230 and 18974
11. One table: what to be able to show

## 1. ISO/IEC 27001:2022 (Annex A, technological controls)

| Control | What it asks | What a repository can show | Rule |
|---|---|---|---|
| 8.4 Access to source code | Read and write access is controlled | Protected main branch, no force push, no direct push, reviewed access list | 9 |
| 8.8 Technical vulnerabilities | Known flaws are found and fixed in time | Dependency scan in the pipeline, a fix trail per alert | 8 |
| 8.9 Configuration management | Configuration is defined and controlled | Lock files committed, configuration as code, images built from the repository | 3, 10 |
| 8.11 Data masking, 8.33 Test information | No real personal data where it is not needed | Synthetic or masked test data | 5 |
| 8.15 Logging, 8.16 Monitoring | Events are recorded and watched | Audit log of sensitive actions, alerts that reach a person | 5, 6 |
| 8.24 Cryptography | Encryption is used by rule | TLS everywhere, encrypted storage, keys apart from data | 4, 5 |
| 8.25 Secure development life cycle | Rules for building software exist and operate | A pipeline on every repository, tests in it, merges that wait for it | 9 |
| 8.26 Application security requirements | Security needs are identified before building | Requirements written with the work | 5 |
| 8.27 Secure architecture and engineering principles | Design follows written principles | An architecture document that matches what runs | 10 |
| 8.28 Secure coding | Coding follows a secure standard | **This skill is that standard.** Plus static analysis on every change and findings tracked to closure | all |
| 8.29 Security testing | Security is tested before acceptance | Secret scan, static analysis and dependency scan as gates | 9 |
| 8.30 Outsourced development | Outside developers follow the same rules | The same pipeline gates for contractor and agent code | 12 |
| 8.31 Separation of environments | Development, test and production are apart | Separate configuration and credentials per environment | 9 |
| 8.32 Change management | Every change is controlled | Reviewed merge requests linked to a reason | 9 |

Auditors ask in the room: "What stops a hard-coded password reaching your main branch?" and "Show me a review that caught a security problem." Evidence produced by the process beats evidence produced for the audit. A certificate does not end liability: in Blauw v Nebu the certified supplier was still sued over a missing second factor.

## 2. ISO/IEC 5055 and ISO/IEC 25010

ISO/IEC 5055 measures the internal structure of software by counting severe weaknesses in four areas. It is the closest thing to a standard for the code itself, and it can be written into a contract as an acceptance criterion.

| Area | Weaknesses it counts (examples) | Rule |
|---|---|---|
| Security | hard-coded credentials, missing input validation, injection, improper array index validation | 3, 4, 5, 6 |
| Reliability | resources not released, missing timeouts, unchecked errors, data integrity not managed | 6 |
| Performance efficiency | expensive work in loops, a connection per call instead of a pool | 10 |
| Maintainability | duplicated code, high complexity, **hard coding of literals**, excessive component size, layers that bypass each other | 3, 7, 10 |

ISO/IEC 25010:2023 names the nine qualities a product is judged on: functional suitability, performance efficiency, compatibility, interaction capability, reliability, security, maintainability, flexibility and safety. Use them as the headings of a quality section in a data room.

## 3. SOC 2 (Trust Services Criteria)

| Criterion | What the auditor tests | Rule |
|---|---|---|
| CC6 Logical access | Access is granted per person, reviewed, removed; secrets are managed | 4, 5 |
| CC7 System operations | Vulnerabilities and incidents are detected and handled | 6, 8 |
| CC8.1 Change management | Each sampled change was authorised, tested, approved by someone other than its author, and deployed by a controlled path | 9 |
| A1 Availability | Backups exist and a restore was tested | 9 |
| C1 and P Privacy, confidentiality | Data is classified, kept only as long as needed, deleted on request | 5 |

A Type II report covers a period: the control must have operated every time. One change pushed straight to production in the period is a finding.

## 4. HIPAA (45 CFR 164.312, technical safeguards)

Applies when the software stores or moves health information of identifiable persons in the United States.

| Safeguard | In the code | Rule |
|---|---|---|
| Access control, unique user identification (required) | One account per person, no shared logins | 5 |
| Emergency access procedure (required) | A documented break-glass path that is logged | 5 |
| Automatic logoff (addressable) | Sessions end after inactivity | 5 |
| Encryption and decryption (addressable) | Encrypt at rest; keys stored apart from the data | 4, 5 |
| Audit controls | Record and be able to examine every access to health data | 5 |
| Integrity | Detect improper change or destruction | 6 |
| Person or entity authentication | Verify who is asking | 5 |
| Transmission security | TLS on every hop | 5 |

"Addressable" does not mean optional: implement it or document why an equivalent was chosen. A proposal of January 2025 would make encryption, a second factor, a 72-hour restore, six-monthly scans and yearly penetration tests mandatory. It is not final as of December 2026; the current rule remains in force. Build to the proposal, do not describe it to a customer as law.

## 5. PCI DSS 4.0.1 (when card data is in scope)

| Requirement | In the code | Rule |
|---|---|---|
| 6.2.1 | Software is developed to a secure standard through its whole life cycle | all |
| 6.2.3 | Custom code is reviewed before release, by someone other than the author when done by hand | 9 |
| 6.3.2 | An inventory of your own and third-party components exists | 8 |
| 6.4.3 | Every script on a payment page is authorised, integrity-checked and listed with a reason | 8 |
| 6.5.1 | Each production change has a reason, an impact note, an approval, a test and a way back | 9 |
| 6.5.3, 6.5.5 | Pre-production is separate; no live card numbers in it | 5, 9 |
| 8.6.2 | **No passwords hard coded in scripts, configuration files or source code** | 4 |

## 6. OWASP Top 10:2025 and ASVS

| Risk | Rule |
|---|---|
| A01 Broken access control (now includes request forgery) | 5 |
| A02 Security misconfiguration | 3, 5 |
| A03 Software supply chain failures (new scope: build and distribution too) | 8 |
| A04 Cryptographic failures | 4, 5 |
| A05 Injection | 6 |
| A06 Insecure design | 5, 10 |
| A07 Authentication failures | 5 |
| A08 Software or data integrity failures | 8, 9 |
| A09 Security logging and alerting failures | 5, 6 |
| A10 Mishandling of exceptional conditions (new: failing open, swallowed errors) | 6 |

Use the OWASP Application Security Verification Standard as the detailed checklist when a customer asks for proof per requirement.

## 7. GDPR

| Article | In the code | Rule |
|---|---|---|
| 5 and 25 | Collect the minimum, by default; privacy built in from the design | 5 |
| 17 and 20 | Data can be deleted and exported per person | 5 |
| 28 | Every processor that sees personal data is known and under contract | 8 |
| 30 | A register of what is processed, why and where | 10 |
| 32 | Security appropriate to the risk: encryption, access control, tested recovery | 4, 5, 9 |
| 33 | A breach can be detected and reported within 72 hours, which needs logs | 5, 6 |

## 8. Dutch norms

- **NEN 7510:2024** is the ISO 27001 and 27002 of Dutch healthcare, with extra requirements, and is required by law for care information systems. **NEN 7513** adds what to log about access to patient data; **NEN 7512** covers data exchange. A supplier to a care provider will be asked for it.
- **BIO** (Baseline Informatiebeveiliging Overheid) is what municipalities, provinces and water boards must follow, aligned with ISO 27001:2022. A supplier to a road authority or municipality gets its requirements passed on in the contract.
- **Cyberbeveiligingswet** (the Dutch NIS2 law) is in force since August 2026. It binds listed sectors, and they pass duties to their suppliers.

## 9. EU product law

| Law | Status | What it asks of the code |
|---|---|---|
| Product liability (Directive 2024/2853) | applies to products on the market since 9 December 2026 | Software is a product, also as a service. Liability without fault for damage from a defect, including a missing security update. Keep evidence of tests and decisions |
| Cyber Resilience Act (Regulation 2024/2847) | reporting since September 2026, the rest from December 2027 | An SBOM, vulnerability handling, secure updates, technical documentation. A pure browser app is not in scope by itself; software that runs at the customer is |
| Data Act (Regulation 2023/2854) | since September 2025; no switching charges from 12 January 2027 | A customer of online software may switch with two months' notice. Export of all their data in a common format, 30 days to fetch it, full erasure after. See `why-sales-fail.md`, section 4 |
| AI Act | transparency since August 2026; high risk from December 2027 | A chat must say it is AI. Record which model and prompt produced an output |

## 9a. What customers and sectors pass on to a supplier

| Source | What it means for a small supplier |
|---|---|
| Security questionnaires (SIG Lite has 128 questions, SIG Core 627; the cloud variant is CAIQ) | An enterprise customer sends one before signing. Every answer needs evidence. The table in section 11 covers the questions about development |
| DORA (Regulation (EU) 2022/2554), for suppliers to banks, insurers and payment firms | The contract must give the customer audit and inspection rights, help during an incident, tested continuity plans, and an exit path with the data returned in a usable format |
| European Accessibility Act, in force since 28 June 2025 | Consumer-facing services such as web shops, banking and transport must be accessible. WCAG level AA is the core of what a site or app has to meet, through the standard EN 301 549 |
| NIST SSDF (SP 800-218) | The secure development framework customers cite: prepare the organisation, protect the software, produce well-secured software, respond to vulnerabilities |
| SLSA | Levels of proof that a build came from the reviewed source: a scripted build, a hosted build with signed provenance, an isolated build |
| OWASP lists for LLM applications and for agents | See `agents.md` when the product contains or is built by an agent |

## 10. Open source

- **ISO/IEC 5230** (OpenChain licence compliance): know every component, its licence and its obligations; have a person and a process for it.
- **ISO/IEC 18974** (OpenChain security assurance): know every component's known vulnerabilities and handle them.
- An SBOM in SPDX or CycloneDX per release is the evidence for both.

## 11. One table: what to be able to show

| Question an auditor or buyer asks | The evidence |
|---|---|
| Where is your coding standard? | This skill, in the repository's docs or linked from them |
| What stops a secret reaching main? | A secret scan that blocks the merge, and its history |
| Who can change production? | Branch protection and a list of accounts |
| Show me a change from idea to production | A merge request with reason, review, green pipeline, deploy record |
| What is inside your product? | An SBOM per release with licences |
| How do you know it works? | Test results from the pipeline, not from a laptop |
| What if your server is gone? | The date and result of the last restore test |
| Who else sees the data? | A register of processors with contracts |
| Who owns this code? | Written assignments from every author, and a record of human decisions where AI wrote |
