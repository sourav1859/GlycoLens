# Meal-log actions handoff

Goal: implement the user-approved per-entry Edit and Delete from log plan.

The existing editor and revision/cancellation APIs remain authoritative. Active
personal/simulation log rows expose actions; cancelled/unclassified rows are read-only.
Delete means nutrition exclusion with retained revision/forecast history, disclosed
in the confirmation. Cancelled history uses original meal date; there is no in-place
restore. Return destinations are restricted to same-workspace lists.

Source changes cover shared log actions/delete confirmation, safe navigation,
saved-record editor loading/reload/return, scoped notifications, forecast membership,
responsive CSS and optional native-dialog focus/dismissal controls. No backend code,
schema, scientific model or provider setting changed.

The current work is local and uncommitted. Checks and exact browser/install evidence
are recorded in the [implementation report](../reports/meal-log-edit-delete-2026-12-06.md).
New human assistive-technology/physical-device and managed persistence acceptance
are not inferred from authored browser fixtures. Existing acceptance ledgers remain
qualified. No new cloud account or data was created.

Next action: review the installed meal log and retained-history behavior. Commit
or GitHub publication requires a new explicit user instruction for this feature.
