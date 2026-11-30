# C03 — CODE overlay handoff

Status: implementation candidate, NO_GO production. No parent modifications.
Branch campaign/code-c03, baseline 67b6671b0aff8b40e2710535cde0ea6601f337cf.

## Components
- ingest.py: immutable byte snapshot; storage.py: attributed FTS5 retrieval.
- repository_inventory.py: pinned local Git tree metadata.
- code_symbols.py and tools/code-symbols/symbols.mjs: static syntax extraction.
- code_graph.py: conservative import candidates, not runtime proof.
- code_context.py: lexical metadata selection with byte budget.
- engineering_context.py: combined historical and technical evidence.
- parent_port.py: trusted in-process authorization adapter.
- tools/code-symbols/parent-contract.ts: transport-neutral envelope, nested context intentionally unknown.

## Acceptance gates (all pending execution)
1. Run existing and new Python tests; install pinned TS dependency, generate lockfile, run Node tests and typecheck contract.
2. Complete original K00 source audit and random source range verification; do not replace original IADev roadmap.
3. Bind inventory blob OIDs to exact extracted bytes; implement bounded orchestration and hard process deadlines, secret filtering and resource isolation.
4. Normalize cross-language schemas, validate graph inputs, resolve path/ID collisions and import candidates; verify graph size limits.
5. Verify excerpt provenance against source bytes and exact excerpt ranges; benchmark retrieval quality and token budgets.
6. Implement authenticated parent transport, strict nested schema validation, tenant-bound storage and revocation tests; never expose caller-selected filesystem paths.
7. Parent kernel authorizes, runtime invokes, cognition consumes evidence; parent records receipts and telemetry. No child execution authority.
8. Test real repository fixtures, including agente monorepo aliases, and validate failure states before any merge or deployment.

No tests have been executed in this campaign. No claim of production readiness or real tenant isolation.
