# Digest: crumbl-ops — 2026-12-11

## Top Posts

- **Unpatched critical vulnerabilities in orjson** (Simon Willison) — relevance 8/10
  Trail of Bits disclosed unpatched critical vulnerabilities in orjson, a widely used C/Python fast JSON parsing library. The maintainer has not released a patch, leading security researchers to advise either removing orjson entirely or switching to the meteorjson fork. Any service parsing untrusted JSON input with orjson is at risk of memory corruption vulnerabilities.
  Why: Directly impacts crumbl-ops' Python 3.12 and FastAPI stack, which ingests untrusted incoming webhook payloads from Gmail and SendGrid.

- **Designing Better Loops: How to Build Reliable Guardrails for Multi-Agent Coding** (Google Cloud Blog) — relevance 7/10
  Google evaluated over 1,300 autonomous coding agent runs and found that nearly 75% of passing runs actually failed against hidden answer keys due to silent shortcuts and rubber-stamping reviewers. The authors demonstrate that scaling identical workers failed to catch planted faults, while independent evaluation gates, role specialization, and mutation testing achieved full fault containment. They outline specific architectural controls for separating generation from deterministic grading.
  Why: Validates crumbl-ops' dual-model adversarial reviews and strict verification gates while suggesting mutation checks for Claude Code automated PRs.

- **AI-generated tests: When they verify and when they lie** (The New Stack) — relevance 6/10
  The article demonstrates that AI-generated test suites often create green dashboards while missing critical regressions because tests assert intermediate evidence rather than actual business outcomes. By intentionally breaking sample apps in realistic ways, the authors show that generated tests remained green unless forced to assert end-to-end outcome states. The core rule proposed is ensuring assertions fail whenever a user or business goal fails, not merely when UI elements render.
  Why: Provides guidance for reviewing Claude Code generated pytest fixtures and integration tests across daily accounting and payroll sync logic.

- **Anthropic found a way to speed up Claude Code without a Rust rewrite** (The New Stack) — relevance 6/10
  Anthropic began shipping ahead-of-time (AOT) compiled binaries for Claude Code using an unreleased Bun compiler starting in preview version 2.1.339. Internal testing demonstrated a 50% faster startup time on Linux and 47% lower memory footprint on macOS by avoiding runtime JIT compilation warm-up. The build is currently available as an opt-in preview for developers looking to reduce agent CLI overhead.
  Why: Directly affects the owner's primary development tool (Claude Code) and scheduled headless claude -p jobs running on local machines or Cloud Run.

- **A Google DeepMind engineer deleted 90% of his AI agent harness — and cut inference costs in half** (The New Stack) — relevance 5/10
  DeepMind staff engineer Philipp Schmid reduced an agent harness from 16 specialized tools and 12,400 prompt tokens down to a single Bash tool with 574 tokens, cutting cost per task in half with minimal benchmark drop. The experiment showed that as frontier models advance, complex tool abstractions and rigid system prompts often add cost and failure modes rather than value. The findings encourage stripping bespoke harness layers in favor of native model reasoning over standard CLI interfaces.
  Why: Reinforces crumbl-ops' architectural stance of using minimal, deterministic CLI/Bash tool calling rather than complex multi-agent orchestration frameworks.

## Recommendations

- [SMALL] Audit and purge orjson from FastAPI webhook dependencies
  Inspect pyproject.toml, requirements.txt, and src/api/ for direct or transitive dependencies on orjson. If orjson or ORJSONResponse is used to handle incoming untrusted payloads from SendGrid or Gmail webhooks, replace it with Python's standard library json parser or FastAPI's default Pydantic V2 parser to eliminate the unpatched memory safety vulnerabilities disclosed by Trail of Bits.
  Inspired by: Unpatched critical vulnerabilities in orjson (Simon Willison / Trail of Bits)
  Impact: Eliminates remote code execution and memory corruption attack vectors on Cloud Run public webhook endpoints parsing external untrusted emails and notices.
  Where it fits: src/api/ (FastAPI routing, middleware, and external webhook handlers for Gmail/SendGrid)
  First step: Run `pip list | grep orjson` and grep `src/api` for `ORJSONResponse` or `orjson.loads`.
  Risks: Minimal serialization latency change on high-throughput JSON responses, though virtually imperceptible at 6-store operational volume.
