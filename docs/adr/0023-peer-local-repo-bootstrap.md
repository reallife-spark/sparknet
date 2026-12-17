# 0023 — Peer-local repo bootstrap over master-hosted Gitea

## Status

Proposed

## Context

ADR 0008 (Home, proposed 2026-11-29) records owner decisions: SparkNet Gitea is master-hosted and peer-accessed; master has access to all Gitea accounts; a peer-node creates the working folder/repo locally and pushes to master-hosted Gitea, which receives issue tracking. This is distributed git, not Gitea DB/data-volume sharding. Peer repo creation must adapt the Home new-repo procedure (`05_Knowledge/docs/agents/new-repo-procedure.md`) for SparkNet peer-node constraints. SparkNet rls-ui deployments are separate from this-system/Home rls-ui.

## Decision

Peer-local repo bootstrap uses a distributed-git flow:

1. **Create local working copy on peer-node** at a role-local path. Apply the selected spine tier from `vault_templete`/Home procedure; do not copy Home control-plane files.
2. **Create/register canonical repo on master-hosted Gitea** (`10.100.0.1:4230` overlay, service `git-forge`, existing master boundary). Master Gitea owns repo objects, accounts, permissions, and issue tracking.
3. **Set remotes on peer-local repo**: `origin` = master Gitea canonical remote; optional `github` mirror only by explicit policy. No secrets committed.
4. **Register/provenance**: record the unit in the appropriate SparkNet/Home registry surfaces without copying code into Home. Peer-local repos are not granted master-wide Gitea account authority by default.
5. **Access model**: peers access master Gitea over overlay; credentials/tokens are provisioned by master-controlled flow and never stored in git. Gitea remains overlay-only, no public bind, no authority-plane mounts.

## Consequences

- Easier: peers can work locally with normal git while master retains canonical forge/issue control.
- Easier: reuses Home spine/registry discipline without inventing Gitea storage sharding.
- Harder: requires explicit credential/bootstrap automation and failure-mode runbooks (master Gitea unavailable => local work continues, push/issues deferred).
- Forbidden: splitting Gitea internal DB/data volume across peers; granting peer bootstrap flow authority-plane mounts/keys; binding Gitea publicly; conflating SparkNet rls-ui with Home/this-system rls-ui.
