# AzText Claude Code Skills

A project-specific skill pack for engineering the AzText Python text-processing library.

## Installation

Copy the `.claude/` directory into the root of your AzText repository:

```bash
cp -R .claude /path/to/aztext/
```

Or extract this archive directly into the AzText repository root. Claude Code discovers project skills from `.claude/skills/<skill-name>/SKILL.md`.

## Included skills

| Skill | Responsibility |
|---|---|
| `aztext-orchestrator` | End-to-end coordination and quality gates |
| `aztext-python-architecture` | Package architecture and public API |
| `aztext-python-implementation` | Python implementation standards |
| `aztext-arabic-nlp` | Arabic Unicode normalization and NLP boundaries |
| `aztext-text-processing` | Cleaning, tokenization, statistics, keywords, similarity |
| `aztext-testing` | Unit, integration, regression, property, CLI, packaging tests |
| `aztext-code-quality` | Lint, typing, maintainability, diff review |
| `aztext-security` | Security and supply-chain audit |
| `aztext-performance` | Reproducible benchmarks and optimization |
| `aztext-documentation` | English active documentation and example verification; preserve Arabic processing support |
| `aztext-release` | Build, distribution validation, release readiness |

## Recommended use

Start a Claude Code session in the AzText repository and ask:

> Read the repository instructions and invoke `$aztext-orchestrator`. Execute the AzText engineering plan end-to-end. Use the specialist skills whenever their domain is involved. Do not claim a quality gate passed without running it and inspecting the result. Preserve existing user work and do not publish externally without my explicit authorization.

For focused work, invoke the relevant skill directly, for example:

- `$aztext-arabic-nlp` to implement or audit Arabic normalization.
- `$aztext-testing` to build a robust test suite.
- `$aztext-release` to validate wheel and source distributions.

## Important behavior

Skills provide instructions; they do not grant permissions, create infinite execution time, or guarantee that Claude Code will continue after session/tool limits. Configure Claude Code's permissions appropriately. Keep external publication, destructive operations, remote pushes, and credential use behind explicit user authorization.

## Project-specific conventions

- Python >= 3.10, subject to actual CI verification.
- Core runtime has no mandatory third-party dependencies.
- Arabic transformations that can collapse orthographic distinctions should be configurable and conservative by default.
- Lexical similarity must not be described as semantic similarity.
- Coverage target is a target, not a substitute for meaningful tests.
