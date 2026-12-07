# Profile calorie-target handoff

Implemented the approved optional Profile calorie card using existing dated
nutrition-goal storage and trusted writes. The 2,000 kcal reference fills a field
only; no target is created until Save. Custom 2,200 values are supported. Reads now
separate current applicable targets from exact-date concurrency expectations.

Prior meal-log actions remain local and uncommitted. This increment changes shared
target UI, additive read projection and personal summary invalidation, with no
schema/model/provider changes or managed data mutation. Validation and boundaries
are recorded in the [implementation report](../reports/profile-calorie-targets-2026-12-06.md).

Next action: review Profile and daily progress in the installed local app. GitHub
publication is separate from this implementation request. Do not infer cloud
persistence or human/device acceptance from intercepted synthetic browser fixtures.
