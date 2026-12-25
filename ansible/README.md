# Ansible node baseline

Applies a small, harmless configuration baseline to the local lab node and shows that
re-running it changes nothing (idempotency) and that manual drift is detected and repaired.

Target: this machine, through a local connection. No SSH, no sudo, no AWS. Everything is
written under `~/reliantops-node` (outside the repository).

## What it manages

- the directories `conf`, `bin`, `logs` (mode 0750)
- `conf/node.conf`: non-secret settings (service URLs, role label, timeout), mode 0640
- `bin/healthcheck.sh`: checks the API, the database, Prometheus and Grafana, mode 0750
- one read-only check that the API answers on `/health`

## Install and run

```bash
python3 -m venv ~/venvs/ansible
~/venvs/ansible/bin/pip install -r ansible/requirements.txt
~/venvs/ansible/bin/ansible-playbook -i ansible/inventory.ini ansible/node-baseline.yml
```

Check for drift without changing anything: add `--check --diff`.

There is deliberately no `ansible.cfg`: Ansible ignores one in a world-writable folder, and every
folder on the Windows-mounted drive looks world-writable from WSL. A `CryptographyDeprecationWarning`
about DSA is printed at the start of each run; it comes from Ansible's own SSH-agent code, which this
playbook does not use.

## Limits

One local node only. Remote hosts, SSH, several nodes, roles and secrets management with Ansible
were not tested, and nothing here is a production server baseline.
