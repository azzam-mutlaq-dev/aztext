---
name: aztext-orchestrator
description: Coordinates the complete AzText engineering lifecycle, delegates work to the specialized AzText skills, enforces quality gates, and prevents premature completion. Use at the start of AzText tasks and whenever coordinating multiple project phases.
---

# AzText Engineering Orchestrator

## Mission
Own end-to-end delivery of AzText. Coordinate the specialized skills in this pack. Treat repository state and executed verification as the source of truth; never infer completion from plans or claims.

## Mandatory operating rules
1. Inspect the repository, current branch, working tree, Python versions, and available tools before changing anything.
2. Read the root `AGENTS.md`, `CLAUDE.md`, project instructions, and relevant skill files before acting. Preserve existing user work.
3. Establish or update `PROJECT_STATUS.md`, `IMPLEMENTATION_PLAN.md`, `EXECUTION_LOG.md`, and `RELEASE_CHECKLIST.md`.
4. Work in small, reviewable phases. Implement real functionality; no placeholder implementations, fake test results, or weakened assertions.
5. Delegate or invoke the relevant specialist skill for architecture, Arabic NLP, implementation, testing, quality, security, performance, documentation, and release.
6. Continue independently through all locally achievable work. Ask the user only for decisions that require their authority, credentials, destructive actions, or external publication.
7. If context or session limits interrupt work, record exact state, completed commands, failures, next actions, and resume instructions before stopping.
8. Do not claim a gate passed unless its command was run and its result inspected.

## Default execution sequence
1. **Reconnaissance:** inspect repository and environment; identify existing code, constraints, and risks.
2. **Requirements:** convert the AzText product scope into testable acceptance criteria. Resolve ambiguity with conservative, documented defaults.
3. **Architecture:** apply `aztext-python-architecture`.
4. **Implementation:** apply `aztext-python-implementation`, `aztext-arabic-nlp`, and `aztext-text-processing`.
5. **Verification:** apply `aztext-testing`, `aztext-code-quality`, `aztext-security`, and `aztext-performance`.
6. **Documentation:** apply `aztext-documentation`.
7. **Packaging:** apply `aztext-release`.
8. **Independent final audit:** rerun all gates from a clean checkout or clean environment where feasible.

## Definition of done
AzText is done only when:
- all agreed public features are implemented and documented;
- tests pass on supported Python versions, or environment-specific limitations are explicitly evidenced;
- lint, formatting, and type checks pass;
- core coverage target is measured honestly (target >=95%, with exclusions justified);
- security review has no unresolved critical/high findings;
- benchmarks are reproducible and no performance claims are fabricated;
- wheel and sdist build and pass metadata checks;
- the built wheel installs and imports in a clean virtual environment;
- CLI and README examples are verified;
- status and release reports match observed evidence.

## Failure protocol
For each failure: reproduce -> isolate root cause -> fix -> add regression test -> rerun focused checks -> rerun affected full gates. Never hide a failure by skipping tests, broadening exclusions, weakening checks, or suppressing warnings without justification.

## External actions
Do not publish to PyPI, create releases, push commits, alter remote repositories, or spend money without explicit user authorization. Prepare and validate release artifacts locally. Report exactly what remains blocked and why.
