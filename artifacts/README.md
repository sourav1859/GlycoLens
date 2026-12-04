# Local Artifacts

Generated model weights, forecasts, and evaluation outputs are ignored by default.

Only small, aggregate, non-sensitive results explicitly intended for the capstone report should be committed.

`models/context-profile-staging/` holds quarantined native UOM fold packages.
They are offline validation artifacts, not application-admitted models. Keep their
weights, calibration and completion indexes private. The package recheck command
requires an external trusted digest; see the research README and ADR 0034.
