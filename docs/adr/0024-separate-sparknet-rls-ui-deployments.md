# 0024 — Separate SparkNet rls-ui deployments from Home/this-system rls-ui

## Status

Proposed

## Context

Home ADR 0007/0008 and owner decisions (2026-11-29) require: SparkNet master-node rls-ui has access to all user information and master-node information; peer-node hosts its own rls-ui using local peer information and local AI instance; SparkNet rls-ui deployments are kept separate from the rls-ui for this system/Home. Master-hosted Gitea is canonical forge/[[issue-tracker|issue tracker]]; peers access it over overlay.

## Decision

- **Separate deployments**: `sparknet-master-rls-ui` and `sparknet-peer-rls-ui` are distinct deployment/config/data/binding units from Home/this-system rls-ui. Shared code may be reused only via explicit versioned contracts/packages; runtime config, data paths, bind addresses, credentials, and capability policy are role-specific.
- **Master SparkNet rls-ui**: separate daemon/service with explicit allowlisted scope for all user information and master-node information needed for SparkNet operations. Excludes authority-plane secrets/material, signer sockets, private keys, raw Home vault secrets, Docker socket, role-vault/home-vault authority mounts. Uses master-hosted Gitea and master-node observability/registry surfaces as declared.
- **Peer SparkNet rls-ui**: separate daemon/service on peer-node, local peer info and local AI instance only. Configures master Gitea endpoint `http://10.100.0.1:4230` for forge/issue access. No master-wide account authority by default; no cross-peer/user data beyond declared contracts.
- **Voice**: both roles keep default-safe voice wiring, loopback Piper only, capability-off fallback, no public bind/auth by default.

## Consequences

- Easier: clear boundary between Home/this-system UI and SparkNet node UIs; role-specific capability policy.
- Harder: two more deployment units to package/test/runbook.
- Forbidden: conflated runtime config/data/bindings with Home rls-ui; public bind/auth bypass; authority-plane mounts; peer gaining master-wide Gitea account authority by default.
