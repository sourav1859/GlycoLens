# Product serving quality and paneer follow-up — November 27, 2026

The user authorized the changes after a read-only comparison of cloud records,
the original private export and the validation/UI code.

## Findings and delivered behavior

- Gopi paneer has a 28 g serving, a 226 g package and four supporting nutrient
  entries. The summary reports fiber zero, but the fiber fact is absent in both
  the original export and cloud archive. It remains browse-only; the UI names
  the missing fiber evidence and marks the displayed value unconfirmed.
- Indian Paneer Tikka has all five supporting entries but a 269 g label versus
  283 g numeric serving. It is now browse-only pending source review. The UI
  displays both fields and does not choose a weight for calculations.
- Search wording is now "meal logging needs review." Known gram serving sizes
  are shown beside source nutrition. Bounded nutrient issues distinguish missing,
  ambiguous, basis, unit and value conflicts.
- The explicit whole-gram label check found 130 source conflicts, including 44
  previously eligible products. The server guard blocks new calculations through
  discovery, legacy entry/search/barcode and portion paths. Favorite capabilities
  agree. Saved meal snapshots retain their original facts.

All 50,020 entities remain browsable. Effective logging counts are **16,376
recipes, 3,738 products and 2,098 ingredients**. The existing sealed release still
contains 3,782 products; eligibility additionally applies guard
`serving-label-grams-v1`. Source archive, canonical rows/fingerprints and active
bundle/serving identities were not rewritten or switched.

## Implementation and checks

Cloud migration `20261127195155_catalog_serving_quality_guard.sql` is applied.
It adds three private invoker helpers and updates nine existing service-only
RPCs. Fixed search paths and restricted execute privileges are retained. Future
compilation uses `full_catalog_v2` with an appended conflict bit. The local web
and API images were rebuilt and activated.

- **52 Python catalog/API tests passed**, including nine new serving-label cases.
- The frontend suite passed **70 tests**; six focused tests cover serving and
  nutrient messages, unconfirmed zeroes and disabled logging.
- Full migration replay and synthetic SQL acceptance passed in disposable plain
  PostgreSQL, including new-meal rejection, legacy detail/barcode, favorites,
  historical snapshot reuse and permission denials. Fixtures rolled back and
  the owned container was removed. This does not require a local Supabase stack.
- TypeScript and production image builds passed. Live cloud/local API checks
  confirmed effective counts, both paneer blocks, exact missing fiber evidence,
  direct portion bypass rejection and a working unaffected product portion.
- **Six live API checks and three real production-browser checks passed**:
  both products remain browse-only, Gopi shows its exact fiber issue/28 g serving,
  and Tikka shows both conflicting serving fields with logging disabled. Private
  screenshots were visually reviewed. Disposable Auth cleanup succeeded.
- Pre/post user, meal and forecast counts/hashes match: one user, four meals,
  four forecasts. Archive metadata and active bundle/serving identities match.
- Logical database size after migration was **294,074,035 bytes**; plus the
  100 MB reserve it remains below the 400 MB operating limit. No retained release
  copy was added. Security advisories match baseline: 27 intentional private-table
  RLS/no-policy INFO findings and one pre-existing Auth warning.

Live browser checks use a disposable Auth identity. Application bootstrap is a
client fixture to avoid writing user/health data; catalog requests use real Auth,
the running API and cloud RPCs. Screenshots and receipts stay ignored/private.
No real account password, user-shared session token or recovery email is used.

## Remaining source work and limits

The conflicting/missing source evidence is quarantined, not corrected by guessing.
Gopi fiber needs an authoritative label/source entry tied to this product; Tikka
needs an authoritative serving/basis reconciliation tied to its source identity.
The parser deliberately does not certify other label formats. This is an
application data consistency check, not independent nutrition/clinical validation.
No Azure changes or public deployment occurred.

Plans 00/01 were updated for status, 03 for UX, 04 for architecture, 08 for safety,
17 for implementation, and 20/21 for source/admission behavior. Plan 06 was
reviewed and unchanged: no schedule or milestone closure changed. Research/model
and scientific-evaluation plans are unaffected. See [ADR 0027](../decisions/0027-product-serving-quality-guard.md).
