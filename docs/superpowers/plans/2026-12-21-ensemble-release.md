# Ensemble Me v1.0.0 Implementation Plan

**Goal** — Release the private rehearsal editing harness with an English entry point and Korean editions.

**Architecture** — Keep dispatch instructions at their existing paths. Use relative links between Markdown guides and standalone SVG and HTML diagrams.

**Tech stack** — Markdown, SVG, HTML, uv, Git and GitHub Releases.

**Spec** — [Release design](../specs/2026-12-21-ensemble-release-design.md)

- [x] Set the project version in pyproject.toml and uv.lock, add LICENSE and remove test-only vendor files from the distribution.
- [x] Pair README.md and four guides with Korean editions, preserve the Shotcraft index and link the style documents and historical records.
- [x] Localize the five diagrams and their standalone pages.
- [ ] Read the Git diff and commit. Request one isolated, read-only review of the commit. Do not write or run test or verification code.
- [ ] Push the release commit and create the private GitHub release at that commit.
