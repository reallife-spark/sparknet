# Architecture decisions

One decision per file, named `NNNN-short-title.md`. Start with:

```markdown
# NNNN — Title

## Status

Proposed | Accepted | Superseded by NNNN

## Context

What forced the decision.

## Decision

What we chose.

## Consequences

What becomes easier, what becomes harder, and what is now forbidden.
```

An ADR is not a status page and not a plan step. Supersede an accepted ADR with
a new one; do not rewrite its history.

## Decisions

- [[docs/adr/0001-local-markdown-issue-tracker|0001 — Local markdown issue tracker]]
- [[docs/adr/0002-by-path-loader-across-roles-and-tests|0002 — One by-path loader across roles and tests]]
- [[docs/adr/0003-listener-route-policy|0003 — One listener interface with explicit route policy]]
- [[docs/adr/0004-envelope-catalog|0004 — One envelope catalog in the authz module]]
- [[docs/adr/0005-console-surface-table|0005 — One console surface table]]
- [[docs/adr/0006-stage-the-provenance-split|0006 — Stage the provenance split along lifecycle seams]]
- [[docs/adr/0007-complete-the-provenance-lifecycle-split|0007 — Complete the provenance lifecycle split]]
- [[docs/adr/0008-signer-operation-catalog|0008 — One signer operation catalog]]
- [[docs/adr/0009-issue-module|0009 — Issue module: one local issue model]]
- [[docs/adr/0010-skill-catalog|0010 — Skill catalog: one engine, four family adapters]]
- [[docs/adr/0011-understand-core-split|0011 — Understand core: schema, production, algebra, facade]]
- [[docs/adr/0012-openshell-sandbox|0012 — OpenShell as the peer execution sandbox]]
- [[docs/adr/0013-sandbox-policy-authority|0013 — Sandbox policy authority and recreation]]
- [[docs/adr/0014-keep-authz-behind-one-facade|0014 — Keep `sparknet-authz.py` as one deep module, split only behind its facade]]
- [[docs/adr/0015-memory-filter-adapter-boundary|0015 — The memory filter is a WebUI adapter, not fabric runtime]]
- [[docs/adr/0016-pin-agx-base-digest|0016 — Pin the AGX L4T base image by digest]]
- [[docs/adr/0017-defer-live-kv-capture|0017 — Defer live vLLM KV capture until a pinned connector exists]]
- [[docs/adr/0018-keep-gpu-embedder-behind-vllm-embed|0018 — Keep a GPU-backed embedder behind the vllm-embed profile]]
- [[docs/adr/0019-eval-audit-report-channel|0019 — Peer eval records reach the Master as a signed audit report]]
- [[docs/adr/0020-skill-catalog-access|0020 — Skill access is a catalog plus a search tool, not a sorted picker]]
- [[docs/adr/0021-agx-llm-engine|0021 — The AGX text engine is llama.cpp/llama-server, not vLLM]]
- [[docs/adr/0022-federated-admin-identity-offline-break-glass|0022 — Federated admin identity with an offline break-glass path]]
- [[docs/adr/0023-peer-local-repo-bootstrap|0023 — Peer-local repo bootstrap over master-hosted Gitea]]
- [[docs/adr/0024-separate-sparknet-rls-ui-deployments|0024 — Separate SparkNet rls-ui deployments from Home/this-system rls-ui]]
