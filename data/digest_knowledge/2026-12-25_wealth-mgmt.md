# Digest: wealth-mgmt — 2026-12-25

## Top Posts

- **☕🤖Tutorial: Find the $1,000 a Year You’re Wasting on Subscriptions (Let AI Audit Your Statements)** (The AI Break) — relevance 8/10
  Demonstrates an AI workflow to audit banking statements, identifying recurring charges, projecting annual drag, and generating keep/downgrade/cancel suggestions. The process leverages deterministic transaction aggregation paired with LLM categorization to highlight cash leaks.
  Why: wealth-mgmt already aggregates Plaid transactions, making an automated subscription audit engine a natural value-add to the spending analysis module.

- **History Doesn’t Repeat Itself, But It Often Rhymes** (The Macro Compass) — relevance 8/10
  Analyzes the surge in debt-funded corporate capex for AI (projected at 10% of GDP, mirroring the 1990s Japanese asset bubble and exceeding DotCom leverage) occurring under tight monetary conditions and sticky inflation. It provides quantitative frameworks comparing current leverage cycles to historical precedents to guide asset allocation.
  Why: Provides high-conviction macro signals directly applicable to wealth-mgmt's FRED indicator tracking and Gemini-driven thesis generation.

- **The new ChatGPT for Financial Services gets smarter with GPT-6.3 Astra** (OpenAI Blog) — relevance 7/10
  OpenAI launched tailored financial workflows evaluating corporate debt covenants, multi-period financial amendments, and consensus screener data. The model demonstrates improved multi-turn financial reasoning by distinguishing organic revenue from acquisition-driven growth across filings.
  Why: The financial reasoning patterns demonstrated for decomposing corporate balance sheets and debt cushions can inform prompt structures used in wealth-mgmt's investment thesis generator.

- **IRS offers more flexibility on education tax credit** (Accounting Today) — relevance 7/10
  Details upcoming Treasury and IRS proposed regulations regarding the Education Freedom Tax Credit (Federal Scholarship Tax Credit), allowing parents to claim tax credits for contributions supporting private, charter, and home-schooling expenses. State-level adoption is actively evolving with staggered timelines.
  Why: Directly impacts wealth-mgmt's 529 education savings and tax-aware strategy modules by introducing alternative or complementary tax-advantaged vehicles to 529 accounts.

- **Fed’s inflation gauge rises to three-year high, odds of rate hike grow** (CFO Dive) — relevance 6/10
  Reports on core inflation metrics reaching multi-year highs alongside tight labor metrics, driving increased market probabilities for Fed tightening. Former Fed officials emphasize that financial conditions remain loose despite policy rates.
  Why: Signals key FRED inflation series to track automatically to calibrate the platform's macro digest and duration exposure models.

## Recommendations

- [MEDIUM] Implement Automated Recurring Subscription & Cash Drag Auditing
  Build an algorithmic detection pipeline over Plaid transaction data that identifies recurring cadences (monthly/quarterly/annual), calculates annualized cash drag, and prompts Gemini to categorize items into keep, downgrade, or cancel recommendations in the spending narrative.
  Inspired by: ☕🤖Tutorial: Find the $1,000 a Year You’re Wasting on Subscriptions (Let AI Audit Your Statements)
  Impact: Delivers immediate, actionable cash savings insights from existing aggregated bank feeds, enhancing the advisory value of the spending module.
  Where it fits: Spending analysis and transaction categorization engine (FastAPI + SQLite).
  First step: Write a SQL query against existing local SQLite transactions that groups identical amounts and merchant clean names occurring at roughly 28-32 or 360-370 day intervals.
  Risks: Potential false positives on essential utilities or variable insurance charges, requiring user confirmation before flagging as discretionary drag.

- [SMALL] Add Corporate Leverage & Capex-to-GDP Macro Tracking
  Integrate FRED series tracking Nonfinancial Corporate Debt to GDP and Private Capex Borrowing into the macro economic analysis module, feeding these ratios into the Gemini prompt pipeline to evaluate systemic debt cycle risks alongside interest rates.
  Inspired by: History Doesn’t Repeat Itself, But It Often Rhymes
  Impact: Enhances investment thesis accuracy by contextualizing asset valuation multiples against corporate debt cycles and Fed liquidity constraints.
  Where it fits: Macro economic analysis module (FRED API client + Gemini thesis generator).
  First step: Identify and add the appropriate FRED series IDs for corporate non-financial debt and core PCE into the current daily/weekly FRED sync job.
  Risks: Macro leverage ratios update on a quarterly lag and may generate overly defensive theses during persistent bull trends if not weighted appropriately.

- [MEDIUM] Model Education Tax Credits in 529 Planning Engine
  Expand the 529 education savings planner to incorporate projected federal scholarship tax credits and state-specific education credit rules alongside standard 529 compounding and qualified withdrawal models.
  Inspired by: IRS offers more flexibility on education tax credit
  Impact: Prevents over-allocation into 529 accounts by identifying when direct tuition tax credits yield superior after-tax efficiency.
  Where it fits: 529 education savings planning and tax-aware portfolio strategy services.
  First step: Add a configurable rule engine or calculation function in FastAPI comparing net out-of-pocket credit benefits against 529 state tax deduction and tax-free growth benefits.
  Risks: Proposed regulations are subject to final rule changes and state-by-state participation variances, requiring clear disclaimers for advisory use.
