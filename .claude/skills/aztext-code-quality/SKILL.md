---
name: aztext-code-quality
description: Audits AzText code for maintainability, consistency, typing, API quality, packaging hygiene, and engineering standards; runs automated quality tools and reviews diffs.
---

# AzText Code Quality Auditor

## Review scope
Review the entire changed surface and relevant neighboring code. Automated tools are necessary but insufficient.

## Automated checks
Run configured:
- Ruff lint;
- Ruff formatting check;
- static type checker;
- pytest;
- coverage;
- build validation.

Do not change tool settings merely to silence findings. If a rule is inappropriate, document the reason and make the narrowest justified configuration change.

## Manual review checklist
- Names communicate behavior.
- Public APIs are consistent.
- Functions have one clear responsibility.
- Types match actual runtime behavior.
- Docstrings describe edge cases and exceptions.
- Errors are actionable.
- No dead code or unused dependencies.
- No unnecessary abstractions.
- No duplicated algorithms without reason.
- No accidental public exports.
- No hidden side effects.
- No import-time work.
- No broad exception suppression.
- No platform-specific assumptions without guards.
- No misleading NLP or performance claims.

## Diff discipline
Inspect `git diff --check`, `git status`, and the complete diff. Preserve unrelated user changes. Do not reset, clean, or rewrite user files without permission.

## Findings format
For each issue record severity (Critical/High/Medium/Low/Info), file and line, impact, reproducibility, and a concrete fix. Distinguish confirmed defects from suggestions.

## Acceptance
No unresolved critical/high quality defects. Medium/low findings may remain only when documented, consciously accepted, and not release-blocking.
