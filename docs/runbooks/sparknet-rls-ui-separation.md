# SparkNet rls-ui separation runbook (draft)

## Scope

Separate SparkNet node rls-ui deployments from Home/this-system rls-ui. Master and peer are separate services/config/data/bindings.

## Master (`sparknet-master-rls-ui`)

- Bind loopback by default (`127.0.0.1:8787` draft). No public bind, auth required.
- Allowlisted scope: Gitea accounts/orgs/repos/issues metadata, SparkNet peer inventory/health/registry metadata, master-node operational status.
- Deny: authority-plane secrets/material, signer sockets, private keys, raw Home vault secrets, Docker socket, role-vault/home-vault authority mounts.
- Gitea: master canonical `http://10.100.0.1:4230`, audited all-accounts access via master-controlled flow.
- Voice: default-safe off, loopback Piper `127.0.0.1:8790`, capability-off fallback.

## Peer (`sparknet-peer-rls-ui`)

- Bind loopback by default. No public bind, auth required.
- Allowlisted scope: peer-local repo metadata, peer-local operational status, peer-local AI instance status.
- Deny: master-wide user information, all-Gitea-accounts authority, authority-plane secrets/material, signer/keys/docker/role-vault/home-vault authority mounts.
- Gitea: master endpoint `http://10.100.0.1:4230`, peer-scoped access, no master-wide account authority.
- AI: peer-local AI instance only by default.
- Voice: default-safe off, loopback Piper, capability-off fallback.

## Operator evidence required

Runtime bind/auth checks, overlay reachability, credential flow, and real device/audio validation are operator-only; not inferred from dev host.
