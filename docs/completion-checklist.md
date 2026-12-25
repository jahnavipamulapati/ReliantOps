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
| 8 | Image vulnerabilities: Trivy | Partial: pinned scanner, image and repository scans recorded, Trivy gate in CI; no remediation of findings, no Git history scan |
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
- Decide whether Alertmanager is in scope or a documented limitation.
- Alert lab runs and the Kubernetes failure test added to `docs/reliability-testing.md` (section 13, 2026-12-25).
- Docker credential helper fails in WSL; a temporary config is the workaround.
- Fill the remaining "pending measurement" ledger rows only from real evidence.

## Portfolio showcase (after the technical layers)

- Architecture diagram, runbooks and troubleshooting guide added 2026-12-25 (commit `ddd8c0a`); teardown steps added to the README (commit `73c8d2b`).
- Dated dashboard and firing-alert screenshots added to the README 2026-12-25 (commit `73c8d2b`); the owner agreed to use the screenshot instead of a recording.
- README final pass and resume bullets taken only from ledger rows marked Ready.
- Before the repository is made public: full secret scan of the history, read the evidence file as a stranger would, add a license.

## Working rules

- Extend the project; do not restructure it or drift from the original design.
- Every claim needs a dated command output; state limitations next to every number.
- No deadline: do each item properly, and keep this list current.


## Schedule to 2027-01-05

Added 2026-12-22. Target: portfolio-ready by Tuesday 2027-01-05. This replaces the earlier
"no fixed deadline" working rule: the date is a target, and no item is dropped without
telling the owner first. An item is Done only when its evidence is recorded in
`docs/metrics-and-evidence.md`.

| Date | Work | Done when | Status |
|---|---|---|---|
| Tue 2026-12-22 | Image scan analysis; repository scan; record results | Findings understood and recorded | Done |
| Wed 2026-12-23 | Pin base digest and Python packages; add pinned Trivy and promtool checks to CI; test on a pull request | Green CI run on the pull request | Done (commits `2a87705`, `b493d3a`, `cff500e`, `7ce6067`; draft PR #1 run green). Terraform check and Prometheus and Grafana pins moved to 2027-01-02. Also done: alert lab repeated on the pinned image (commits `fb7a61a`, `60a8279`) |
| Thu 2026-12-24 | PostgreSQL backup and restore test | Restore verified, evidence recorded | Done early on 2026-12-23 (commit `29799ec`); live-volume restore not tested |
| Fri 2026-12-25 | Ansible part 1: install, inventory, first playbook | Playbook runs on a local target | Done early on 2026-12-24 (commit `6d27c59`) |
| Sat 2026-12-26 | Ansible part 2: repeat-run check | Second run shows no changes | Done early on 2026-12-24: second run changed=0; drift detected and repaired |
| Sun 2026-12-27 | Kubernetes prep: install kind, memory plan with Compose stopped | Cluster starts | Done early on 2026-12-24 (`kind` v0.33.0, `helm` v4.3.3) |
| Mon 2026-12-28 | Deploy the API and database on the cluster | Health checks pass | Done early on 2026-12-24 (commit `cdb4f0e`) |
| Tue 2026-12-29 | Helm chart for the same deployment | Install and upgrade work | Done early on 2026-12-24 (commit `023f879`) |
| Wed 2026-12-30 | Kubernetes buffer and evidence | Evidence recorded | Done early on 2026-12-24: evidence recorded, including a short failure test |
| Thu 2026-12-31 | Incident-summary script, part 1 | Collects alert state, metrics and logs | Done early on 2026-12-24 (commit `5741da4`) |
| Fri 2027-01-01 | Incident-summary script, part 2, tested against the alert lab | Summary matches a real lab alert | Done early on 2026-12-24: both reports match the recorded lab alerts of 2026-12-23 |
| Sat 2027-01-02 | Lab runs added to the reliability doc; Prometheus and Grafana image pins; Terraform validate and `helm lint` in CI; rebuild checks | Committed | Done early on 2026-12-25 (commits `cd8c1d9` and `658372c`); the rebuild check covered the API image only |
| Sun 2027-01-03 | Architecture diagram, runbooks, troubleshooting guide | In the repository | Done early on 2026-12-25 (commit `ddd8c0a`) |
| Mon 2027-01-04 | README final pass, dated Grafana screenshots, alert recording, interview pack | Showcase assets ready | In progress since 2026-12-25: README and screenshots done (commit `73c8d2b`); interview pack left |
| Tue 2027-01-05 | Pre-publication clean-up, final test and CI run, decision on going public | Clean report | Planned |

### What portfolio-ready means

- Every layer exists in a small, honest form with dated evidence in the tracker.
- Known gaps are written down as limitations; nothing is claimed without evidence.
- The repository has a README, an architecture diagram, runbooks and screenshots.
- The history has passed a full secret scan, and the evidence file has been read as a stranger would.
- Resume bullets come only from ledger rows marked Ready.
- Making the repository public stays the owner's decision; AWS deployment stays deferred.

### Risks and rules

- Kubernetes is the riskiest item (3.7 GiB of WSL memory); the 2026-12-30 buffer is deliberate.
- Every session starts with the environment check, because WSL restarts have each needed a recovery.
- Cut order if behind, announced before any cut: the Helm chart shrinks to the simplest working version, the incident script stays a plain collector, polish tasks compress. If Kubernetes is blocked, document what was tried and finish the other layers.
- Checkpoint: if clearly behind by 2026-12-27, decide whether to shrink scope or move the date.
- Learning modules and full mock interviews are not scheduled; they run as short drills alongside, or after 2027-01-05.
