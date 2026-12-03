"""Frozen study metadata and participant-paired metrics; never an app accuracy badge.

Metadata admission is deliberately stricter than an inventory of candidate IDs.
No holdout outcome is needed to freeze a manifest. Unknown alias/access history
keeps confirmation blocked, rather than turning an unused ID into a new person.
"""

from dataclasses import asdict, dataclass, fields
import hashlib
import json
from math import isfinite
from collections import defaultdict

import numpy as np


@dataclass(frozen=True)
class ComparisonProtocol:
    version: str = "context-comparison-study-1"
    contexts: tuple[str, ...] = ("C0", "C1", "C2", "C3")
    history_samples: int = 288
    bootstrap_seed: int = 20261203
    bootstrap_draws: int = 20000
    primary_family_size: int = 6
    sensitivity_tolerance_mg_dl: float = 0.001
    leaves: tuple[int, ...] = (15, 31)
    folds: int = 3
    estimators: int = 160
    learning_rate: float = 0.04
    training_seed: int = 20261016
    feature_version: str = "context_profiles_v1"
    feature_counts: tuple[int, ...] = (89, 113, 127, 133)

    def __post_init__(self):
        if asdict(self) != {field.name: field.default for field in fields(self)}:
            # Only the reviewed protocol is admitted; a new design needs a new version.
            raise ValueError("protocol differs from the reviewed frozen configuration")


def freeze_manifest(records, *, consumed_identity_groups, precision_justification, protocol=None):
    protocol = protocol or ComparisonProtocol()
    if not isinstance(precision_justification, str) or not precision_justification.strip():
        raise ValueError("development-based precision justification required before outcomes")
    fields = {
        "source",
        "release",
        "subject_id",
        "identity_group",
        "role",
        "rights_reviewed",
        "access_audited",
        "outcomes_opened",
        "channels",
        "insulin_compatible",
        "timezone_provenance",
    }
    identities = {}
    qualified = []
    seen = set()
    for row in records:
        if set(row) != fields or row["role"] not in {"train", "calibration", "test"}:
            raise ValueError("strict metadata-only subject manifest required")
        if any(
            not isinstance(row[k], str) or not row[k].strip()
            for k in ("source", "release", "subject_id", "identity_group", "timezone_provenance")
        ):
            raise ValueError("source-qualified identity and timezone provenance required")
        if row["source"].lower().startswith("dexcom"):
            raise ValueError("sandbox is not a training or validation source")
        if (
            row["rights_reviewed"] is not True
            or row["access_audited"] is not True
            or row["insulin_compatible"] is not True
        ):
            raise ValueError("rights/access/insulin compatibility audit is incomplete")
        if not {"cgm", "insulin", "carbs", "protein", "fat", "fiber"} <= set(row["channels"]):
            raise ValueError("paired C0–C3 cohort lacks a required channel")
        key = (row["source"], row["release"], row["subject_id"])
        if key in seen:
            raise ValueError("duplicate source-qualified subject")
        seen.add(key)
        identity = row["identity_group"]
        if identity in identities and identities[identity] != row["role"]:
            raise ValueError("identity crosses study roles")
        identities[identity] = row["role"]
        if row["role"] != "train" and (
            row["outcomes_opened"] is not False or identity in consumed_identity_groups
        ):
            raise ValueError("holdout was consumed or its access history is unknown")
        qualified.append({**row, "channels": sorted(row["channels"])})
    if set(identities.values()) != {"train", "calibration", "test"}:
        raise ValueError("three disjoint study roles required")
    value = {
        "schema_version": "comparison-subject-manifest-1",
        "protocol": asdict(protocol),
        "precision_justification": precision_justification,
        "subjects": sorted(qualified, key=lambda r: (r["source"], r["release"], r["subject_id"])),
    }
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {**value, "sha256": hashlib.sha256(canonical.encode()).hexdigest()}


@dataclass(frozen=True)
class PairedMetric:
    subject: str
    event: str
    context: str
    errors: tuple[float, ...] | None
    failed: bool = False
    model_identity: str = "unqualified-authored-example"

    def __post_init__(self):
        if not self.subject or not self.event or self.context not in {"C0", "C1", "C2", "C3"}:
            raise ValueError("qualified metric identity required")
        if self.errors is not None and (
            len(self.errors) != 24
            or any(isinstance(v, bool) or not isfinite(v) for v in self.errors)
        ):
            raise ValueError("24 finite matched-target errors required")
        if self.failed and self.errors is not None:
            raise ValueError("failed forecast cannot contribute errors")


def paired_summary(rows, earlier, later, *, protocol=None):
    rows = tuple(rows)
    protocol = protocol or ComparisonProtocol()
    index = {}
    if earlier == later or earlier not in protocol.contexts or later not in protocol.contexts:
        raise ValueError("two distinct reviewed contexts required")
    if len({row.model_identity for row in rows}) > 1:
        raise ValueError("context pairing must hold full model/experiment identity fixed")
    for row in rows:
        key = (row.subject, row.event, row.context)
        if key in index:
            raise ValueError("duplicate evaluation event/context")
        index[key] = row
    a = {(s, e): r for (s, e, c), r in index.items() if c == earlier}
    b = {(s, e): r for (s, e, c), r in index.items() if c == later}
    if a.keys() != b.keys():
        raise ValueError("contexts must use the identical prespecified event cohort")
    pairs = [(a[k], b[k]) for k in sorted(a) if a[k].errors is not None and b[k].errors is not None]
    failures = sum(r.failed for r in a.values()) + sum(r.failed for r in b.values())
    base = {
        "attempted_events_per_context": len(a),
        "paired_scored_events": len(pairs),
        "failed_forecasts": failures,
        "unscored_events": len(a) - len(pairs),
    }
    if not pairs:
        return {
            **base,
            "status": "NO_MATCHED_OUTCOME",
            "macro_mae_delta": None,
            "demonstrated_incremental_benefit": False,
        }
    by_subject = defaultdict(list)
    for left, right in pairs:
        by_subject[left.subject].append(
            float(np.mean(np.abs(right.errors)) - np.mean(np.abs(left.errors)))
        )
    values = np.array([np.mean(by_subject[s]) for s in sorted(by_subject)])
    delta = float(values.mean())
    bounds = None
    descriptive = None
    if len(values) > 1:
        rng = np.random.default_rng(protocol.bootstrap_seed)
        samples = []
        for start in range(0, protocol.bootstrap_draws, 256):
            samples.extend(
                values[
                    rng.integers(
                        0,
                        len(values),
                        size=(min(256, protocol.bootstrap_draws - start), len(values)),
                    )
                ].mean(axis=1)
            )
        descriptive = np.quantile(samples, [0.025, 0.975]).tolist()
        tail = 0.05 / (2 * protocol.primary_family_size)
        bounds = np.quantile(samples, [tail, 1 - tail]).tolist()
    first = np.abs(np.array([p[0].errors for p in pairs]))
    second = np.abs(np.array([p[1].errors for p in pairs]))
    within_delta = float((second <= 10).mean() - (first <= 10).mean())
    p95_delta = float(np.quantile(second, 0.95) - np.quantile(first, 0.95))
    return {
        **base,
        "status": "EXPLORATORY_MATCHED_OUTCOMES",
        "subjects": len(values),
        "macro_mae_delta": delta,
        "descriptive_95_ci": descriptive,
        "simultaneous_family_95_ci": bounds,
        "family_size": protocol.primary_family_size,
        "within_10_delta": within_delta,
        "p95_absolute_error_delta": p95_delta,
        "paired_statistical_gate_passed": bool(
            bounds is not None
            and bounds[1] < 0
            and failures == 0
            and len(pairs) == len(a)
            and within_delta >= 0
            and p95_delta <= 0
        ),
        "demonstrated_incremental_benefit": False,
        "limitation": "Statistical direction is not confirmation or clinical validation; cohort precision/access eligibility must be independently established.",
    }


def score_context_examples(examples, forecasts):
    """Research-only common-outcome metric integration; never admits app accuracy.

    Calling this on authored examples verifies arithmetic, not data eligibility.
    Real study use still requires the separately frozen source/subject protocol.
    Missing predictions remain explicitly unscored, never zero-error results.
    """
    from research.evaluation.metrics import score_forecast
    from research.models.adapters.persistence import PersistenceForecastAdapter

    levels = ("C0", "C1", "C2", "C3")
    if set(examples) != set(levels) or set(forecasts) != set(levels):
        raise ValueError("explicit C0–C3 examples and prediction availability required")
    reference = examples["C0"]
    for example in examples.values():
        if (
            example.target != reference.target
            or example.request.target_history != reference.request.target_history
        ):
            raise ValueError(
                "comparison requires the identical history, origin and held-out target"
            )
    baseline = PersistenceForecastAdapter()
    baseline.load()
    baseline_metrics = score_forecast(reference, baseline.predict(reference.request))
    rows = {}
    for level in levels:
        result = forecasts[level]
        if result is None:
            rows[level] = {"status": "UNSCORED", "metrics": None}
            continue
        if result.context_start != examples[level].request.context_start:
            raise ValueError("result history start differs from the reviewed request")
        metrics = score_forecast(examples[level], result)
        errors = tuple(
            predicted - point.value
            for predicted, point in zip(result.median, reference.target.points)
        )
        metrics["within_10_mg_dl"] = sum(abs(error) <= 10 for error in errors) / len(errors)
        metrics["p95_absolute_error"] = float(np.quantile(np.abs(errors), 0.95))
        if dict(result.metadata).get("deterministic") != "true":
            low, high = result.quantile_values(0.1), result.quantile_values(0.9)
            metrics["whole_curve_covered"] = float(
                all(
                    a <= point.value <= b for a, point, b in zip(low, reference.target.points, high)
                )
            )
        rows[level] = {"status": "SCORED", "metrics": metrics}
    return {
        "status": "RESEARCH_METRICS_ONLY",
        "requested_contexts": 4,
        "scored_contexts": sum(row["status"] == "SCORED" for row in rows.values()),
        "unscored_contexts": sum(row["status"] == "UNSCORED" for row in rows.values()),
        "baseline": {"kind": "persistence", "metrics": baseline_metrics},
        "contexts": rows,
        "accuracy_admission": "NOT_ESTABLISHED_BY_SCORING",
    }
