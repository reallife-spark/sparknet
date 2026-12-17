# Peer repo bootstrap runbook (draft)

## Scope

Peer-local working folder/repo on peer-node; master-hosted Gitea canonical remote for push and issue tracking. No Gitea DB/data-volume sharding.

## Preconditions

- Master Gitea overlay surface healthy at `10.100.0.1:4230` (master-only, overlay-only, no authority mounts).
- Peer has overlay reachability to master; no public bind.
- Credentials/tokens provisioned by master-controlled flow; never stored in git.
- Target peer-local path is role-local and not under Home.

## Dry-run (safe)

```sh
peer-node/scripts/sparknet-peer-repo-bootstrap.sh \
  --name <repo> --owner reallife-spark --path /srv/sparknet/repos/<repo> \
  --spine full --role peer --gitea http://10.100.0.1:4230
```

Expected: prints plan, `mode: dry-run`, canonical origin, issue tracking master-gitea-canonical, no mutation.

## Apply (G2 implementation pending)

`--apply` is intentionally refused until master-controlled credential/repo-registration flow is wired and audited. Do not bypass.

## Failure modes

- **Master Gitea unavailable**: peer continues local work; push/issue tracking deferred; retry after overlay/forge recovery. No split-brain authority grant.
- **Peer unavailable**: master marks peer repo unavailable/stale in registry/provenance view; no deletion of canonical Gitea repo objects/issues.
- **Credential failure**: fail closed; no partial remote/registry mutation without audit record.

## Authority-plane safety

No signer keys/operational keys/docker.sock/role-vault/Home-vault authority mounts. No unauthenticated public bind. No secrets in git.
