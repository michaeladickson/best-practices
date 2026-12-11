# Digest: wealth-mgmt — 2026-12-11

## Top Posts

- **NextLM switched to a bigger Nvidia AI model — and performance got worse** (The New Stack) — relevance 8/10
  When NextLM upgraded to a larger LLM for prospect ranking, performance degraded until they adopted a two-tier cascade architecture. They retained a fast, cheap heuristic ranker for the bulk of data and confined the expensive model strictly to the ambiguous 15% decision boundary under deterministic constraints.
  Why: It provides a clear architectural blueprint for wealth-mgmt to optimize transaction categorization and investment screening by reserving Gemini calls strictly for low-confidence decision boundaries.

- **Accurate, trustworthy agents via OKF concepts and Apache Ossie models** (Google Cloud Blog) — relevance 8/10
  Google details how relying on LLMs to interpret loosely described business metrics causes hallucinations and mismatched financial definitions. By binding LLM workflows to explicit semantic models and versioned concept definitions, agents request verifiable metrics rather than generating unvalidated aggregation logic.
  Why: Directly addresses how wealth-mgmt can ground Gemini when generating spending reports and investment theses so that portfolio metrics and savings calculations remain strictly deterministic and auditable.

- **Unpatched critical vulnerabilities in orjson** (Simon Willison) — relevance 7/10
  Trail of Bits discovered critical vulnerabilities in the widely used Python C-extension JSON library orjson, which remains unpatched by upstream maintainers. Python developers handling untrusted inputs are advised to check dependencies and migrate to standard parsers or Trail of Bits' meteorjson fork.
  Why: Wealth-mgmt is built on Python 3.12 and FastAPI, an ecosystem where orjson (and ORJSONResponse) is standard practice for high-throughput API endpoints.

- **sqlite-utils migrations, for repeatably applying schema changes to a SQLite database (Advent Day 10)** (Simon Willison) — relevance 7/10
  Simon Willison demonstrated sqlite-utils v4.3, adding CLI capabilities to record SQLite database structural changes directly into a migrations.py script. This provides a lightweight, repeatable mechanism to manage SQLite schema versions and migrations across local database instances.
  Why: Wealth-mgmt relies on a local SQLite database alongside remote Supabase, making lightweight, code-defined schema migrations directly applicable without heavy ORM baggage.

- **Adobe CEO says AI is a ‘headwind’ for parts of the business** (CFO Dive) — relevance 7/10
  Adobe's executive leadership acknowledged that generative AI is acting as a near-term revenue headwind for its core creative subscription tools as workflows adapt to generative tools. The disclosure reflects growing market pressure and multiple compression across incumbent SaaS application providers.
  Why: Provides real-world empirical data for the owner's interest in SaaS bifurcation, commodity vs fortress software moats, and distressed enterprise software dynamics.

## Recommendations

- [SMALL] Implement Decision-Boundary Cascading for Transaction Categorization
  Introduce a fast deterministic filter (exact merchant mapping and regex rules) for Plaid transactions, routing only ambiguous transactions (e.g. unknown vendors or multi-category retailers) to the Gemini API.
  Inspired by: NextLM switched to a bigger Nvidia AI model — and performance got worse
  Impact: Drastically cuts Gemini API costs, reduces classification latency, and prevents LLM regressions on obvious recurring expenses like subscriptions and utility bills.
  Where it fits: Transaction categorization pipeline between Plaid ingestion and the Gemini batch categorization worker.
  First step: Profile the existing cached transaction table to identify the percentage of exact-match recurring merchants that can bypass Gemini entirely.
  Risks: Regex and deterministic rules require initial curation and periodic maintenance to handle edge cases or merchant name formatting changes.

- [MEDIUM] Implement a Deterministic Semantic Layer for Financial Thesis Generation
  Precompute all core portfolio and lifestyle metrics (savings rate, net worth delta, asset allocation, factor tilts) deterministically in Python/SQL before passing them as an immutable context dictionary to Gemini, preventing the model from computing or inferring formulas.
  Inspired by: Accurate, trustworthy agents via OKF concepts and Apache Ossie models
  Impact: Eliminates mathematical hallucinations and inconsistent aggregation in spending summaries and automated investment theses, ensuring institutional-grade accuracy for advisory tools.
  Where it fits: Macro digest analysis, spending narrative generator, and investor profile context builder.
  First step: Define a Pydantic schema containing strictly computed financial summary metrics and test Gemini thesis generation solely using fields from this schema.
  Risks: Requires writing explicit calculation code for every metric that Gemini is allowed to cite, temporarily increasing development overhead for new analytical features.

- [SMALL] Audit and Remediate FastAPI JSON Serialization Dependencies
  Inspect virtual environments and dependency locks for orjson; if found in FastAPI route responses or Plaid/FRED payload processing, evaluate swapping to meteorjson or Pydantic's built-in v2 serializer.
  Inspired by: Unpatched critical vulnerabilities in orjson
  Impact: Mitigates critical unpatched memory corruption or parsing vulnerabilities when processing incoming payloads from external webhooks or user inputs.
  Where it fits: FastAPI application entry point, dependency configuration (pyproject.toml / requirements.txt), and external API client handlers.
  First step: Run `pip list | grep orjson` or check your dependency tree to confirm if orjson is imported directly or as a transitive dependency.
  Risks: Switching from orjson to default json or meteorjson can theoretically cause minor throughput variations, though likely negligible for wealth-mgmt's workload.

- [SMALL] Add Lightweight CLI-Driven Schema Migrations for Local SQLite
  Adopt sqlite-utils migration scripts to track and apply local schema updates repeatably across development environments and automated test suites without adopting heavy migration suites like Alembic.
  Inspired by: sqlite-utils migrations, for repeatably applying schema changes to a SQLite database (Advent Day 10)
  Impact: Maintains deterministic schema parity for local SQLite caching and state management, reducing manual ALTER TABLE queries and preventing drift between local dev and remote Supabase tables.
  Where it fits: Database initialization and schema management scripts in the wealth-mgmt backend.
  First step: Install sqlite-utils in development and export existing local SQLite schema definitions into a baseline `migrations.py` file.
  Risks: Managing dual schema mechanisms (local SQLite vs remote Supabase PostgreSQL) requires developers to maintain synchronization between distinct SQL dialects.
