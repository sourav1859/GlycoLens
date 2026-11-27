# ADR 0025: Complete private cloud catalog archive

Date: November 23, 2026 local / November 24 UTC. Status: implemented and verified in cloud.

The user explicitly requested all 33,194 source-ready recipes, 5,429 ingredients
and 11,397 products in Supabase Cloud after clarification that the earlier cutover
loaded only 5,546 validated serving entries. A local export alone does not satisfy
this request. The earlier completion claim covered the serving subset only.

Load every row and projected column from the exact approved 14-dataset snapshot
into a separate private `catalog_source` schema. Keep source IDs, relationships,
core nutrition facts, lineage, recipe profiles, compositions and lookup dictionaries.
The retained manifest defines the scope: 774,899 rows, five core nutrient fact
types, selected gold columns, no customer/health/pricing/non-gold records, source
roles, image binaries/prompts or freeform lineage transformation text. This is a
complete copy of that exported catalog scope, not an entire Azure database clone
or a continuously replicated source.

Use compact relational columns and indexed foreign keys instead of the previously
measured 510 MB generic JSONB archive. Source UUIDs stay UUID; native integers and
booleans keep their types; ordinary decimal strings become exact NUMERIC and are
stringified with scale during verification. The two product ingredient quantity
fields stay text because 437 source strings in each use exponent notation. SQL
analysis can cast those fields to NUMERIC explicitly. Source timestamp strings
stay text: copying a naive timestamp must not invent timezone semantics. Arrays
remain JSONB. A private ordinal preserves the original deterministic export order.

Four bounded, service-only RPCs implement begin, idempotent batch import, paged
readback and completion. Direct browser and service-role schema access is revoked;
RLS is enabled as an additional boundary. The app's trusted RPC allowlist does not
include archive operations. Fixed dataset registries, qualified identifiers, fixed
search paths and exact row shapes constrain privileged SQL. A singleton immutable
snapshot rejects replacement/conflicting retries; completed data rejects mutations.

Native destination credentials are unavailable. Reuse the configured private
server connection with persistent HTTP, <=1,000 rows / bounded bytes per batch,
short transient retries and durable dataset progress. This costs more round trips
than native COPY but avoids creating credentials or exposing a new general SQL API.
Native client COPY is used only in disposable restore/sizing tests. No source writes,
hosted reset, global cleanup, secret rotation or subscription upgrade is needed.

Before completion, download **every** cloud row, reconstruct the original UTF-8
JSONL and compare each dataset's SHA-256, byte count and row count to the original
manifest. Independently count and validate ordinal continuity and foreign/polymorphic
relationships in PostgreSQL before sealing. Client verification receipts are trusted
operator attestations; the server independently enforces counts/relationships but
does not recreate the Python byte serializer. Completed archive records are not
nutrition-approved merely because their bytes match the source.

Retain the existing validated `catalog` release and app behavior. Archive rows do
not become app recommendations, editable meal ingredients or forecasts implicitly.
Existing users, meals, forecasts and historical snapshots must remain unchanged.
Partial loads remain visibly `loading` and resume from committed ordinals. No
destructive rollback command is supplied; interruption preserves the original
serving release and the partially loaded private archive for investigation.

Capacity acceptance remains measured database + 100,000,000 bytes growth reserve
<=400,000,000 bytes. Enforce the guard during import and inspect final hosted size.
Logical database size is not a physical disk/WAL peak measurement or a disaster
recovery test. See [test cases](../testing/catalog-full-archive-test-cases.md) and
[completion report](../reports/catalog-full-cloud-archive-2026-11-23.md).
