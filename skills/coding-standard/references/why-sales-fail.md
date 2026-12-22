# Why software sales go wrong, and what to have ready

Large companies with lawyers, auditors and bankers lost deals, money and years over things that could be checked beforehand. This file sorts those cases by cause and turns each cause into something you can show. Researched December 2026; sources at the end. Where a figure comes from an adviser's blog and not from a court, a law or a study, it says so.

## Contents
1. The seven causes
2. What a finding costs
3. What to show, per cause
4. Selling software in the EU: the customer may leave
5. Why a small team can do this better, and where it is weaker
6. What an agent with a screen can prove
7. Sources

## 1. The seven causes

**Cause 1: the seller did not own the core.**
eBay bought Skype for 2.6 billion USD in 2005. The peer-to-peer code that made it work stayed with a company of the founders, under a licence. When eBay wanted to sell in 2009, the founders sued over that code and the sale was blocked. eBay said in a filing that writing a replacement might cost functions or customers. It was settled by giving the founders 14 per cent of Skype. One buyer left.

**Cause 2: the numbers could not be rebuilt.**
- Frank, 2021: sold to JPMorgan for 175 million USD on 4.25 million users. There were about 300,000. The director of engineering refused to generate fake users; an outside data scientist did it. The founder got 85 months in prison and an order to pay 287.5 million USD in restitution. The buyer's proof had been a count of rows, not a sample of people.
- HeadSpin, 2024: recurring revenue included customers who had never agreed to pay, amounts above the contract, and customers who had left. The founder got 18 months. A company valued at 1.1 billion USD was sold in what press sources call a fire sale.
- Autonomy, bought by HP in 2011: an English court found in 2022 that its true finances had not been disclosed, and in 2025 set the loss on the main claim at 646 million GBP. The court also held that HP would have bought anyway, at 23.00 instead of 25.50 GBP a share. The truth would have cost the seller a tenth of the price.

**Cause 3: selling what does not exist yet.**
Saama, a subscription software company, was valued at 435 million USD in 2021, down from 505 after the buyer found accounting anomalies. A further 67.5 million was promised if targets were met within weeks. The founder had custom work rewritten as licences and sold products that were not built. Customers cancelled and asked for their money back. In September 2026 the court awarded no extra payment, and 7.3 million USD in damages against the founder.

**Cause 4: a security problem came along with the purchase.**
Yahoo, TIO, Starwood and Change Healthcare are in `cases.md`, section 1. The pattern is the same each time: the weakness was there before the sale and nobody had looked.

**Cause 5: a third party had a say.**
- Adobe and Figma, 2023: 20 billion USD, ended after objections from the EU and UK competition authorities. Adobe paid a fee of 1 billion USD.
- Windsurf, 2025: a reported 3 billion USD offer from OpenAI lapsed. Press reports name Microsoft's rights to OpenAI's technology as one cause. Google then paid a reported 2.4 billion for a licence and hired the chief executive; another company bought the rest within days.
- Zoom and Five9, 2021: 14.7 billion USD, voted down by Five9's shareholders. Payment was in Zoom shares, which had fallen since the announcement.

**Cause 6: everything hung on one person.**
In small sales the thing being bought is often the owner: the customers, the knowledge and the passwords. Buyers notice during the review and slowly stop answering. There is no solid statistic for small software sales; brokers' figures for signed letters of intent that never close run from 30 to over 50 per cent, without published data behind them.

**Cause 7: it fell apart after the signature.**
BCG looked at 32 software deals from 2013 to 2017. In a third of them revenue fell by more than 10 per cent in the three months after closing; uncertainty among customers about the future of the product is named as a likely reason. SRS Acquiom studied 1,174 private deals: 28 per cent saw at least one claim after closing, and the median later payment ("earnout") came to 17 per cent of its maximum. Treat a promised later payment as a bonus, not as price.

## 2. What a finding costs

Indications from one adviser who does these reviews for investors (a blog, not a study):

| Finding | Cost to repair | What happens to the price |
|---|---|---|
| Breaks at twice today's load | 150,000 to 400,000 USD, 6 to 12 months | Repair cost off the price, or held back until it is fixed |
| Copyleft code in the core | 80,000 to 250,000 USD, 3 to 9 months | Repair cost plus 30 to 50 per cent, or the buyer walks |
| One person knows a key part | 12,000 to 60,000 USD, 1 to 3 months | A bonus to stay, or a lower price; no deal if that person has left |
| A claim that turns out untrue | none | The deal ends. The finding is not the problem any more, trust is |

The last row is why rule 11 exists. A weakness you name yourself is a line in the price. The same weakness found by the buyer puts every other claim in doubt.

## 3. What to show, per cause

| Cause | Have ready before the first conversation |
|---|---|
| 1. Ownership | A signed assignment from everyone who wrote or designed anything, to the company that sells. A list of what you do not own, with the licence and whether it passes to a new owner |
| 2. Numbers | For each figure you quote: the query or export that makes it, the date, and who is left out. Recurring revenue is a signed contract, invoiced, paid and still in use. A sample a buyer can call |
| 3. Not built yet | A feature list with three columns: live, being built, idea. Only the first column is in the offer |
| 4. Security | The dated result of a scan, a restore, and a test in which one customer tries to reach another's data |
| 5. Third parties | Every contract that needs consent to transfer. Every service the product cannot run without, and what replaces it. For an AI model: which model, its cost per customer, and the result of the same test on a second model |
| 6. One person | A release and a restore done from the runbook by someone else, with the date. Accounts and domains in the company's name |
| 7. Afterwards | A plan for the first 90 days: who tells the customers what, what keeps its name and price, who stays and for how long |

Start with `python scripts/sale_check.py <repository>`. It reads what a repository shows by itself: keys left in the history, copyleft in what ships, missing lock files, work that exists on one laptop, one person behind every commit, missing papers. It ends with the list it cannot see.

## 4. Selling software in the EU: the customer may leave

Regulation (EU) 2023/2854, the Data Act, applies since 12 September 2025 and covers most online software sold to customers in the EU, whatever the size of the seller. It changes what a buyer pays for: a long contract no longer holds a customer.

- The contract must let the customer switch with at most two months' notice and at most 30 days of transition (article 25). Penalties for ending a fixed term early are not forbidden, but must be told beforehand (article 29(4)).
- From 12 January 2027 switching may not cost the customer anything (article 29(1)).
- The customer gets all exportable data in a structured, commonly used, machine-readable format, at least 30 days to fetch it, and full erasure afterwards (articles 25 and 30(5)).
- Work built mainly for one customer has lighter duties (article 31).

A change to this law was proposed in November 2025; check its state before you write a contract. In the code this means two functions that work and are tested: export everything of one customer, and erase everything of one customer. A buyer of the company will ask to see both.

## 5. Why a small team can do this better, and where it is weaker

Better, if it starts today:

- **Nothing to dig up.** Skype's code, Starwood's reservation system and Autonomy's accounts were years old when they surfaced. With one repository and few authors, every right and every figure can be traced from the first commit.
- **No reason to inflate.** Frank, HeadSpin and Saama bent the truth to reach a valuation or a target. Without investors or a promised later payment there is no target to bend it for.
- **The check costs minutes.** A scan on every edit and a sale check every week is something a company with a hundred repositories finds hard to introduce, and one with a single repository can do now.

Weaker, and to be said out loud:

- **One person is the product.** That is cause 6 at its worst. Only a runbook someone else has used changes it.
- **AI wrote part of the code.** What a tool wrote alone may not be protected by copyright. Keep the record of what people decided.
- **A clean repository is not a business.** This standard removes reasons to say no. Customers who pay and stay are the reason to say yes, and no scan produces those.

## 6. What an agent with a screen can prove

Much of the evidence above is made by using the product, not by reading code. An agent that works on a screen can do that every week and keep the picture and the date. We use Hocusclick, our own desktop agent, for work of this kind; any agent that can see and click will do.

| Walk through the product as | Evidence it leaves |
|---|---|
| A new customer: sign up, do the main job, pay in test mode | The product does what the offer says, on a date |
| A customer who leaves: export everything, open the file, cancel, ask for erasure | Section 4 is true |
| Customer A who tries an address of customer B | One customer cannot reach another |
| A new colleague with only the runbook | Which step is missing |
| A buyer who reads the site | Every claim on it, next to the screen that shows it |

It works on test accounts with test data, never types a password or a payment detail, and has no right to change production (see `agents.md`). A walk that fails goes into the report as failed.

## 7. Sources

- Skype: https://www.theregister.co.uk/2009/11/06/ebay_skype/
- Frank, US Department of Justice: https://www.justice.gov/usao-sdny/pr/startup-ceo-charlie-javice-sentenced-85-months-prison-175-million-fraud
- HeadSpin, US Department of Justice: https://www.justice.gov/usao-ndca/pr/silicon-valley-start-founder-sentenced-18-months-prison-wire-fraud-and-securities
- HeadSpin sale: https://techcrunch.com/2024/07/12/headspin-whose-founder-in-prison-for-fraud-sold-to-pe-firm-for-cents-on-the-dollar-sources-say
- Autonomy, press summary of the court, [2025] EWHC 1877 (Ch): https://www.judiciary.uk/wp-content/uploads/2025/07/Autonomy-Corporation-and-others-v-Lynch-and-another-Press-Summary.pdf
- Saama, on the Harvard Law School forum: https://corpgov.law.harvard.edu/2026/10/26/chancery-awards-buyer-damages-for-founders-overly-aggressive-efforts-to-achieve-earnout/
- Adobe and Figma: https://fortune.com/2023/12/18/adobe-figma-breakup-european-regulators-merger/
- Windsurf: https://www.itpro.com/software/development/openais-plan-to-acquire-ai-coding-startup-windsurf-ended-in-disaster-heres-how-the-deal-fell-apart
- Zoom and Five9: https://www.cnbc.com/amp/2021/09/30/zoom-and-five9-agree-to-terminate-acquisition-plan.html
- Small sales, and the lack of data on them: https://dealstream.com/blog/why-small-m-a-deals-die-quietly-and-what-the-data-actually-shows
- BCG on software deals: https://www.bcg.com/publications/2019/software-post-merger-integration-pmi-need-agile
- SRS Acquiom 2026 study, as summarised by DealLawyers: https://www.deallawyers.com/blog/2026/09/srs-acquiom-ma-earnouts-claims-study.html
- Cost per finding: https://mariopeshev.com/software-due-diligence-for-private-equity-the-findings-that-move-a-purchase-price/
- Data Act, full text: https://eur-lex.europa.eu/eli/reg/2023/2854/oj/eng
