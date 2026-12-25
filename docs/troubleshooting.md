# Troubleshooting

Problems met while building this project on Windows with WSL2 and Docker Desktop, and what fixed
them. For a firing alert, use the [runbooks](runbooks/) instead.

**Before a risky fix, take a backup:** `scripts/backup-postgres.sh`. Never use
`docker compose down -v` as a fix; it deletes the database volume.

## Docker

### A pull or build fails with an error about credentials

The Docker Desktop credential helper does not work from WSL on this machine. Public images need no
login, so use an empty configuration for that one command:

```bash
mkdir -p /tmp/dockercfg && echo '{}' > /tmp/dockercfg/config.json
DOCKER_CONFIG=/tmp/dockercfg docker pull <image>
```

`/tmp` is cleared when WSL restarts, so the first line may be needed again.

### "Docker Desktop is manually paused"

Choose Resume in the Docker Desktop menu (the whale icon), wait for "Engine running" and try again.

### Port 8000 or 9090 does not answer after a restart, but the containers are running

Seen after WSL restarts; the cause was not proven. Recreating the containers fixed it, and the data
volumes are kept:

```bash
docker compose up -d --no-deps --force-recreate api prometheus
```

### Drive C: is filling up

Docker Desktop keeps images, containers and volumes in one file, `docker_data.vhdx`. Deleting images
does not always give the space back to Windows. On 2026-12-24 the file was moved to another drive:

1. Back up the database and note the row counts.
2. Stop Docker Desktop, copy `docker_data.vhdx` and compare the checksums.
3. In Docker Desktop, change Settings, Resources, Disk image location, and apply.
4. Check the volumes and row counts before deleting the copy.

## Kubernetes and Helm

### Starting and pausing the local cluster

WSL has 3.7 GiB of memory, so run either the Compose stack or the cluster:

```bash
docker compose stop
docker start reliantops-control-plane
export KUBECONFIG=~/.kube/reliantops-kind.yaml
kubectl get pods -A
```

To go back: `docker stop reliantops-control-plane`, then `docker compose up -d`.

### `helm lint` or `helm install` stops with "pass alembic.ini with --set-file"

The chart takes the migration files from the repository, so there is only one copy of them:

```bash
helm lint infrastructure/helm/reliantops \
  --set-file migration.alembicIni=alembic.ini \
  --set-file migration.envPy=migrations/env.py \
  --set-file migration.versionPy=migrations/versions/3fab77afbf8b_create_services_table.py
```

## Terminal and tools

### Commands fail in a folder that exists

After a WSL or drive restart the terminal can hold an outdated folder. Leave it and come back:
`cd ~`, then `cd` to the project again.

### Git output stops at a colon

Git opened a page viewer. Press `q` to leave, and use `git --no-pager` to avoid it.

### Ansible ignores `ansible.cfg`

Folders on a Windows drive look writable by everyone from WSL, and Ansible ignores a configuration
file in such a folder. This project has none, by design.
