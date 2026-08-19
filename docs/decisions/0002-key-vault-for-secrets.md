# 0002 — Every credential resolves through Key Vault, no exceptions

## Context
This pipeline touches four Azure services (Data Factory, ADLS Gen2, Databricks,
Azure SQL), each needing credentials to talk to the others.

## Decision
No service-to-service credential is ever stored as a literal value in a pipeline
definition, notebook, or config file — every one is a reference to an Azure Key Vault
secret, resolved at runtime. See [`security.md`](security.md) for the mechanism per
service.

## Why
"Just this one dev credential, just for now" is how a hardcoded secret usually enters
a codebase — and once one exists, it's in git history permanently even after it's
"removed." Making Key Vault the only path from day one removes the shortcut before
anyone has a reason to reach for it under time pressure.

## Trade-off accepted
Local development against these pipelines needs access to a (dev) Key Vault instance
rather than being fully self-contained — a reasonable cost for never having a real
credential in version control.
