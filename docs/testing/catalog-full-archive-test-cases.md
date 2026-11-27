# Complete cloud archive acceptance

The user authorized the complete exported gold catalog in Supabase Cloud. This is
separate from activation of foods in the application. Azure stays read-only.

| Case | Requirement and expected evidence | Layer | Result |
|---|---|---|---|
| FA01 | Exactly 14 datasets and 774,899 rows; 33,194 recipes, 5,429 ingredients, 11,397 products | Hosted counts | PASS |
| FA02 | Download every cloud row, reconstruct canonical JSONL and match each original raw SHA-256/byte count | Full-content verification | PASS |
| FA03 | Preserve UUIDs, nulls, empty text, arrays, Unicode, exact decimal strings and source timestamps | Unit + full round trip | PASS |
| FA04 | All declared foreign keys and polymorphic fact/lineage identities resolve | PostgreSQL | PASS |
| FA05 | Repeated batches resume without duplicates; conflicting retries, gaps, malformed fields fail atomically | Isolated PostgreSQL | PASS |
| FA06 | Partial loads cannot be marked complete; completed archive rejects inserts/updates/deletes | Isolated + hosted state | PASS |
| FA07 | anon/authenticated cannot read tables or call archive RPCs; server access remains bounded | PostgreSQL + real HTTP | PASS |
| FA08 | Measure exact indexed compact layout before hosted load; database plus 100 MB reserve <=400 MB | Rehearsal + hosted size | PASS |
| FA09 | Existing active serving release and account/meal/forecast counts remain unchanged | Hosted before/after | PASS |
| FA10 | Wrong cloud project and changed local package are rejected before dispatch; errors do not disclose secrets/rows | Unit/operator guards | PASS |

Synthetic fixtures exercise failure paths in a disposable PostgreSQL process.
The actual approved private package is used only for restore/content verification.
No health, customer, pricing, non-gold data or image binaries are added to scope.

Actual results: [aggregate ledger](catalog-full-cloud-archive-results.json) and [report](../reports/catalog-full-cloud-archive-2026-11-23.md). FA03 includes the source exponent-format fix; FA08 measures logical database/index size, not physical WAL peak.
