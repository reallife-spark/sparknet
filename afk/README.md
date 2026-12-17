# AFK state

This folder holds the AFK pipeline's run state for this repository's issues.

Every repository owns its own AFK state. A run for an issue in this repo writes
`runs/<run-id>/` here and its slice worktree under `worktrees/`. Home's
`02_Daily/afk/` holds only Home-issue runs plus the watcher `daemon.json` and
`stop`; `bin/afk status`, `logs` and `stop` search every registered repo by run
id, so a run resolves from wherever it was written.

## Layout

```text
02_Daily/afk/   (or afk/ without a 02_Daily spine)
├── README.md        # this file (tracked)
├── runs/<run-id>/   # durable run state (ignored)
└── worktrees/       # per-slice worktrees (ignored)
```

A run id looks like `20261205T042054Z-reallife-spark-home-28`: UTC start time
followed by the scope slug. A run directory contains `queue.json`,
`status.json`, `progress.md`, `slices/`, `iterations/`, `review/` and
`incidents/` when they apply.

`runs/`, `worktrees/`, `daemon.json` and `stop` are git-ignored; only this
README is tracked. Repos with a `02_Daily` spine keep the folder at
`02_Daily/afk/`; repos without one use `<repo>/afk/`.
