# Peer repo bootstrap (SparkNet adaptation)

## Function

Adapts the Home new-repo procedure (`/mnt/knowledge/home/05_Knowledge/docs/agents/new-repo-procedure.md`) for SparkNet peer-nodes. Peer-local means the working folder/repo is created on the peer-node; master-hosted Gitea is the canonical remote the repo is pushed to and that receives issue tracking. No Gitea DB/internal data-volume sharding.

## Canonical boundaries

- **Master-hosted Gitea**: app/db/accounts/repo objects/issues/UI/API at overlay `10.100.0.1:4230` (contracts/ports.json:4230, master-node gitea-surface). Master has access to all Gitea accounts.
- **Peer-local working copy**: created on peer-node at a role-local path. Peer owns local files; peer does not gain master-wide Gitea account authority by default.
- **Separate rls-ui deployments**: Home/this-system rls-ui and SparkNet node rls-ui are separate deployments/config/data/bindings. Shared code only via explicit versioned contracts/packages.

## Bootstrap flow (draft, G2)

1. **Interview/route**: confirm name, owner, role, spine tier, target peer-local path. Do not create under Home; do not copy code into Home.
2. **Create local spine**: copy `vault_templete/` equivalent for selected tier into peer-local target. Never overwrite existing folder.
3. **Create/register master Gitea repo**: master-controlled flow creates repo on master-hosted Gitea. Canonical `origin` points to master Gitea overlay endpoint. Optional GitHub mirror only by explicit policy.
4. **Set remotes on peer-local repo**: `origin` = master Gitea canonical remote; `github` only when mirror policy allows. No secrets in git.
5. **Register/provenance**: record unit in SparkNet/Home registries as appropriate (peer-local path + master Gitea canonical remote + mirror policy + spine tier). No code copied into Home.
6. **Verify**: `git diff --check`, spine/registry checks, and role boundary checks. Runtime/operator evidence recorded separately; not inferred from dev host.

## Safety invariants

- No public Gitea bind; overlay-only `10.100.0.1:4230`.
- No signer keys/operational keys/docker.sock/role-vault/Home-vault authority mounts in Gitea or rls-ui wiring.
- No unauthenticated public bind for rls-ui surfaces.
- Credentials/tokens provisioned by master-controlled flow; never stored in git.
- Master Gitea unavailable: peer local work continues, push/issue tracking deferred.
- Peer unavailable: master marks peer repo unavailable/stale per runbook; no split-brain authority grant.

## Status

Draft contract for G1/G2. Implementation slices tracked in sparknet#32-#36 and Home ADR 0008.

## Registry/provenance record (draft)

Peer-local repos are tracked as provenance pointers, not as copied code. A draft record shape:

```json
{
  "name": "repo-name",
  "owner": "reallife-spark",
  "role": "peer",
  "peer_node": "agx64",
  "peer_local_path": "/srv/sparknet/repos/repo-name",
  "canonical_remote": "http://10.100.0.1:4230/reallife-spark/repo-name.git",
  "mirror_remote": "https://github.com/reallife-spark/repo-name.git",
  "mirror_policy": "github-mirror|none",
  "spine_tier": "full|minimal",
  "issue_tracking": "master-gitea-canonical",
  "created_at": "YYYY-MM-DD",
  "status": "registered|deferred|unavailable"
}
```

Rules: no secrets/tokens; no Gitea account authority grants; no code copied into Home/SparkNet registries. Master registry is authoritative for canonical forge/issue tracking; peer registry is authoritative for peer-local path existence.
