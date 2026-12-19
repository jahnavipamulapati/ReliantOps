# ReliantOps: Completion Checklist

Last updated: 2026-12-19. Source of truth for evidence is `docs/metrics-and-evidence.md`;
this file tracks what remains. An item is marked Done only when its evidence is recorded there.

## Original scenarios

| # | Scenario | Status |
|---|---|---|
| 1 | Application unavailable: health check, alert, recovery | Done (live lifecycle, Module 6.11) |
| 2 | HTTP 5xx errors: metrics, alert, investigation | Done (live lifecycle in lab, 2026-12-19) |
| 3 | High latency: metrics, alert | Done (live lifecycle in lab, 2026-12-19) |
| 4 | Infrastructure recreated with Terraform | Partial: network foundation only; validate and recreate test not done |
| 5 | Release validated by CI/CD | Partial: tests, Compose validation, image build; no scanning or delivery step |
| 6 | Inconsistent server configuration: Ansible | Not started |
| 7 | Orchestration: Kubernetes and Helm | Not started |
| 8 | Image vulnerabilities: Trivy | Not started |
| 9 | Credential protection: secrets management | Partial: local env-file separation only |
| 10 | Data recovery: backup and restore | Not tested (gap in section 11.6 of the tracker) |
| 11 | Incident investigation: AI-assisted analysis | Not started; zero-cost approach to be decided |
| 12 | AWS application deployment | Deferred by decision on 2026-12-10 (zero-cost budget) |

## Gaps found along the way

- Prometheus fails to start after WSL restarts (three occurrences); fix the mount or document the limitation.
- Pin the Prometheus and Grafana image versions (currently `latest`).
- Rebuild the running API container on the non-root image and re-verify.
- Add promtool, Trivy and Terraform validate steps to CI.
- Decide whether Alertmanager is in scope or a documented limitation.
- Add the alert lab runs to `docs/reliability-testing.md`.
- Docker credential helper fails in WSL; a temporary config is the workaround.
- Fill the remaining "pending measurement" ledger rows only from real evidence.

## Portfolio showcase (after the technical layers)

- Architecture diagram, runbooks, troubleshooting guide, teardown steps.
- Dated Grafana screenshots and a short alert-lifecycle recording.
- README final pass and resume bullets taken only from ledger rows marked Ready.
- Before the repository is made public: full secret scan of the history, read the evidence file as a stranger would, add a license.

## Working rules

- Extend the project; do not restructure it or drift from the original design.
- Every claim needs a dated command output; state limitations next to every number.
- No deadline: do each item properly, and keep this list current.
