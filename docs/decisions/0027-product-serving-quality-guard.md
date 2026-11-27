# ADR 0027: Product serving quality guard

Date: November 27, 2026. Status: implemented in dedicated development cloud.

Paneer review found a missing supporting fiber fact despite a summary zero,
and an admitted product whose text serving label disagreed with its numeric gram
weight. Complete migration and basic plausibility checks do not resolve these
conflicts. The user authorized the fixes. The database was 294,057,651 bytes;
with the required 100 MB reserve, about 6 MB remained under the 400 MB operating
limit. Another complete serving/discovery copy would exceed that limit.

Add a versioned read/save admission guard without changing sealed archive rows,
canonical payloads, fingerprints, bundle pointers or saved meal facts. Compare
only whole numeric labels ending in `g`, `gram` or `grams`, allowing 1% or 0.01 g
rounding difference, whichever is larger. Do not infer ounces, cups or composite
labels. A mismatch blocks new product calculations and canonical retrieval,
including direct legacy/barcode calls; discovery and favorites remain available.
Previously stored, server-owned meal snapshots retain their original facts.

Details expose bounded per-nutrient evidence issues. Summary values remain source
reports and unsupported values are explicitly marked unconfirmed. Do not create
a missing fiber fact from the product summary. Verified source evidence is needed
before correcting or re-admitting the paneer records.

The active guard is identified as `serving-label-grams-v1` in status responses.
Future source compilation uses `full_catalog_v2`; the appended conflict reason
does not renumber existing bits. Existing v1 releases remain readable. Three
private invoker helpers have no browser/service execute grant; existing public
service RPC permissions and fixed search paths remain in place.

The guard filters 44 previously admitted products, leaving 3,738 effective product
entries and all 11,397 discovery identities. No Azure access, source rewrite,
manual food override or public deployment is included. App rollback can keep the
database guard; changing the guard itself requires a reviewed migration and must
preserve the discrepancy block until evidence or a corrected rule replaces it.
