# ReliantOps: Completion Checklist

Last updated: 2026-12-25. Source of truth for evidence is `docs/metrics-and-evidence.md`;
this file tracks what remains. An item is marked Done only when its evidence is recorded there.

## Original scenarios

| # | Scenario | Status |
|---|---|---|
| 1 | Application unavailable: health check, alert, recovery | Done (live lifecycle, Module 6.11; runbook drill 2026-12-25, commit `ddd8c0a`) |
| 2 | HTTP 5xx errors: metrics, alert, investigation | Done (live lifecycle in lab, 2026-12-19; repeated on the pinned image, 2026-12-23) |
| 3 | High latency: metrics, alert | Done (live lifecycle in lab, 2026-12-19; repeated on the pinned image, 2026-12-23) |
| 4 | Infrastructure recreated with Terraform | Partial: network foundation only; `fmt` and `validate` run in CI since 2026-12-25 (commit `658372c`); recreate test not done |
| 5 | Release validated by CI/CD | Partial: tests on pinned versions, Compose validation, image build, promtool, Trivy gate (green run 2026-12-23); Terraform `fmt` and `validate` and `helm lint` added 2026-12-25 (commit `658372c`); no delivery step |
| 6 | Inconsistent server configuration: Ansible | Done (one local node: idempotent second run, drift detected and repaired, 2026-12-24, commit `6d27c59`); remote hosts and several nodes not tested |
| 7 | Orchestration: Kubernetes and Helm | Done (local single-node `kind` cluster: health checks pass, Helm install and one replica-count upgrade work, 2026-12-24, commits `cdb4f0e` and `023f879`); Helm rollback, application version upgrades and several nodes not tested |
| 8 | Image vulnerabilities: Trivy | Partial: pinned scanner, image and repository scans recorded, Trivy gate in CI; no remediation of findings; Git history scanned for secrets with gitleaks on 2026-12-25 (0 findings) |
| 9 | Credential protection: secrets management | Partial: local env-file separation only |
| 10 | Data recovery: backup and restore | Partial: backup and restore into a throwaway server verified 2026-12-23 (scripts and runbook, commit `29799ec`); restore into the live Compose database not tested; no schedule or off-machine copy |
| 11 | Incident investigation: AI-assisted analysis | Done in a rule-based form, without AI: read-only incident summary script checked against two lab alerts (2026-12-24, commit `5741da4`) and used during a live API-down drill (2026-12-25, commit `ddd8c0a`); no AI model is used and no cause is confirmed automatically |
| 12 | AWS application deployment | Deferred by decision on 2026-12-10 (zero-cost budget) |

## Gaps found along the way

- Prometheus failed to start after WSL restarts (four occurrences, 2026-12-11 to 2026-12-22); mitigated by mounting the whole monitoring folder (commit fa37f78), which passed two restart cycles without the error (2026-12-22 and 2026-12-23; not proof). After that restart, host ports 8000 and 9090 needed the containers recreated; cause not proven.
- Prometheus, Grafana and PostgreSQL images pinned by version and digest 2026-12-25 (commit `cd8c1d9`).
- Refreshed base image adopted 2026-12-23: base pinned by digest, Python packages pinned in `constraints.txt` (53 high, none fixable; commit `2a87705`). The 5xx and latency alert experiments were repeated on the pinned image the same day (commit `fb7a61a`; consistent with 2026-12-19, section 13.5 of the evidence file); `ReliantOpsAPIDown` was not re-run.
- Terraform findings left unchanged: AWS-0104 (unrestricted egress, pending egress review in ADR-003 and ADR-005) and AWS-0178 (VPC flow logs, a cost consideration).
- CI checks added: promtool and Trivy 2026-12-23 (commits `b493d3a` and `cff500e`); Terraform `fmt` and `validate` and `helm lint` 2026-12-25 (commit `658372c`).
- Alertmanager is not configured, so alerts do not send notifications (accepted limitation).
- Alert lab runs and the Kubernetes failure test added to `docs/reliability-testing.md` (section 13, 2026-12-25).
- Docker credential helper fails in WSL; a temporary config is the workaround.
- Fill the remaining "pending measurement" results only from real evidence.
