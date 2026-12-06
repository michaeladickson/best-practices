# Digest: crumbl-ops — 2026-12-05

## Top Posts

- **Claude Code will now summarize your session at 400K tokens instead of 1M** (The New Stack) — relevance 8/10
  Anthropic updated Claude Code (v2.1.334) to trigger session autocompact at approximately 400,000 tokens rather than the previous 967,000-token threshold. The behavior affects both interactive development sessions and headless runs using the -p flag, though users can adjust the auto-compact window in configuration.
  Why: Crumbl-ops relies on headless `claude -p` for scheduled jobs like month-end financial reviews and memory consolidation, where premature autocompact could compress necessary financial context mid-run.

- **Anthropic packaged the software factory. Verification is the piece you need to build.** (The New Stack) — relevance 6/10
  Anthropic's internal development process and its Claude Ship tooling emphasize that writing code is no longer the bottleneck; automated verification, CI triage, and tiered approval policies govern delivery speed. The team cut revert rates by 40% using pre-PR checks, required CI gates, and risk-tiered approval layers.
  Why: Validates the crumbl-ops pattern of strict AST tripwires and the /verify skill, highlighting where agent review workflows are heading across the ecosystem.

- **ty 1.0** (Simon Willison) — relevance 6/10
  Astral has released ty 1.0, a high-performance Python type checker recommended for production use. In large-scale internal adoption at OpenAI, migrating to ty reportedly yielded a median 24x speedup and a 73% drop in peak memory usage.
  Why: For a pure Python 3.12 / FastAPI repo where verification scripts run during agent pre-push checks, faster static analysis directly speeds up Claude Code feedback loops.

- **Ghostty’s creator built a terminal that keeps AI coding agents running after you disconnect** (The New Stack) — relevance 5/10
  Superlogical released Rex, a terminal multiplexer built around libghostty that allows AI coding agents to persist across remote disconnections and execute commands across split panes. It includes native agent skills compatible with Claude Code to run background test suites and capture failures without blocking the main session.
  Why: Offers an alternative multiplexing pattern for long-running Claude Code tasks and testing sessions across remote developer environments.

- **AutoFA: Towards Targeted AI Improvement** (Hugging Face Blog) — relevance 5/10
  NVIDIA introduced AutoFA, an open-source toolkit designed to categorize and diagnose root causes of AI evaluation failures rather than just reporting aggregate scores. It isolates specific failure modes such as benchmark bias and unwarranted constraint invention to target corrective interventions.
  Why: Provides a conceptual framing for analyzing failures in golden-set eval harnesses like the ones gating model string bumps in tests/fixtures/llm_eval/.
