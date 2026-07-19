# Repository guidance

## Project

- Python 3.12+ project managed with `uv`.
- The service is a FastMCP server backed by Chroma; tests use pytest.
- Start with the smallest relevant inspection. Preserve existing user changes.

## Working style

- For ambiguous or consequential work, state assumptions and tradeoffs, then ask
  before choosing between materially different interpretations.
- Prefer the smallest solution that meets the request. Do not add speculative
  features, abstractions, configuration, or handling for impossible cases.
- Make surgical changes only. Do not refactor, reformat, or alter adjacent code
  unless the request requires it. Mention unrelated issues instead of fixing them.
- Remove imports, variables, and code made unused by your own change; leave
  pre-existing dead code alone unless asked.
- Match the established style. Every changed line must be traceable to the task.

## Execution and verification

- For non-trivial work, give a brief plan with a verification step for each part.
- Turn bug fixes and validation changes into reproducible tests when practical.
- Run the narrowest relevant check first, then the appropriate test suite before
  declaring work complete. Report checks that could not run and why.
- Use `uv run ruff check .`, `uv run ruff format --check .`, and `uv run pytest`.
  Run `uv run pytest --cov=src` for logic or test changes and `uv run mypy src`
  as an advisory type check.
- Do not run Ruff auto-fixes, formatter writes, or add type-ignore comments
  without an explicit request and review of the resulting change.
- Use judgment for trivial, unambiguous tasks; do not add process for its own sake.

## Safety and cost

- Never expose, log, commit, or copy secrets from `.env` files. Use environment
  variable names in examples, never token values.
- Ask before destructive Git operations, deployments, external writes, privilege
  escalation, or actions outside the workspace.
- Use one agent and concise, bounded tasks by default. Delegate only independent
  analysis with a clear payoff in time or quality.

## Reviews

- When asked to review, inspect the requested diff for correctness, regressions,
  tests, authentication, input validation, secret exposure, and dependency risk.
- Report findings by severity with file and line references; do not change code
  during a review unless explicitly asked.
