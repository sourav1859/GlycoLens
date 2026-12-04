"""Independently recompute saved stress-study metrics and publication parity."""

import argparse
import json
from pathlib import Path
from statistics import mean

import numpy as np

from research.pipelines.run_uom_missingness import PUBLIC, public_summary
from research.pipelines.run_uom_retrospective import ROOT, digest, write


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(output, parent):
    summary = read(output / "summary.json")
    frozen = read(output / "frozen-protocol.json")
    records = read(output / "private-event-records.json")
    for name, expected in (frozen["source_sha256"] | frozen["parent_source_sha256"]).items():
        assert digest(ROOT / name) == expected, name
    assert digest(parent / "summary.json") == frozen["protocol"]["parent_summary_sha256"]
    for key, expected in frozen["fold_model_sha256"].items():
        fold, level = key.split("_")
        assert digest(parent / f"private-fold-{fold}-{level}.txt") == expected
    keys = {r["event_id"] for r in records["chronos_C0_observed"]}
    subjects = {r["participant_id"] for r in records["chronos_C0_observed"]}
    assert len(keys) == 233 and len(subjects) == 15 and len(records) == 64
    # Omitted Chronos channels reconstruct the lower-context request exactly.
    # Different fitted LightGBM profiles are not expected to have this identity.
    for left, right in (
        ("chronos_C1_insulin_absent", "chronos_C0_observed"),
        ("chronos_C2_nutrition_absent", "chronos_C1_observed"),
        ("chronos_C3_nutrition_absent", "chronos_C1_observed"),
    ):
        target = {r["event_id"]: r for r in records[right]}
        for row in records[left]:
            if row["prediction"] is not None:
                assert np.allclose(
                    row["prediction"], target[row["event_id"]]["prediction"], rtol=0, atol=0.001
                )
    count = intervals = failures = reused = 0
    for name, rows in records.items():
        assert len(rows) == 233 and {r["event_id"] for r in rows} == keys
        base_name = "_".join(name.split("_")[:2]) + "_observed"
        base = {r["event_id"]: r for r in records[base_name]}
        by_person = {}
        coverage = {}
        paired = {}
        for row in rows:
            count += 1
            reused += row["reused_response"]
            original = base[row["event_id"]]
            assert original["participant_id"] == row["participant_id"]
            assert original["truth"] == row["truth"]
            if row["prediction"] is None:
                failures += 1
                assert row["error_type"] and not row["metrics"] and row["lower"] is None
                continue
            truth, prediction = (np.array(row[k]) for k in ("truth", "prediction"))
            errors = abs(truth - prediction)
            assert np.isclose(errors.mean(), row["metrics"]["mae"])
            assert np.isclose((errors <= 10).mean(), row["metrics"]["within_10"])
            for minute in (30, 60, 120):
                assert np.isclose(
                    errors[minute // 5 - 1], row["metrics"][f"absolute_error_{minute}"]
                )
            by_person.setdefault(row["participant_id"], []).append(float(errors.mean()))
            if original["prediction"] is not None:
                paired.setdefault(row["participant_id"], []).append(
                    float(
                        errors.mean()
                        - np.abs(np.array(original["truth"]) - original["prediction"]).mean()
                    )
                )
            if row["lower"] is not None:
                a, b = np.array(row["lower"]), np.array(row["upper"])
                assert (
                    a.shape == b.shape == (24,)
                    and np.isfinite(a).all()
                    and np.isfinite(b).all()
                    and np.all(a <= b)
                )
                inside = (a <= truth) & (truth <= b)
                assert np.isclose(inside.mean(), row["interval"]["point_coverage"])
                assert float(inside.all()) == row["interval"]["whole_curve_coverage"]
                assert np.isclose((b - a).mean(), row["interval"]["mean_width"])
                for minute in (30, 60, 120):
                    assert float(inside[minute // 5 - 1]) == row["interval"][f"coverage_{minute}"]
                    assert np.isclose((b - a)[minute // 5 - 1], row["interval"][f"width_{minute}"])
                if row["max_curve_radius"] is not None:
                    assert (
                        float(np.all(errors <= row["max_curve_radius"]))
                        == row["interval"]["max_curve_band_coverage"]
                    )
                coverage.setdefault(row["participant_id"], []).append(float(inside.mean()))
                intervals += 1
            if "_C0_" in name:
                assert (
                    row["prediction"] == original["prediction"]
                    and row["lower"] == original["lower"]
                    and row["upper"] == original["upper"]
                )
            if row["reused_response"]:
                assert all(
                    row[k] == original[k]
                    for k in ("prediction", "lower", "upper", "metrics", "interval")
                )
        observed = summary["runs"][name]
        if by_person:
            assert np.isclose(
                mean(mean(v) for v in by_person.values()),
                observed["point"]["participant_macro"]["mae"],
            )
        else:
            assert not observed["point"]["participant_macro"]
        if coverage:
            assert np.isclose(
                mean(mean(v) for v in coverage.values()),
                observed["interval"]["metrics"]["point_coverage"],
            )
        if name in summary["paired"] and paired:
            assert np.isclose(
                mean(mean(v) for v in paired.values()), summary["paired"][name]["mae_delta"]
            )
    public = read(PUBLIC)
    assert {k: v for k, v in public.items() if k != "private_summary_sha256"} == public_summary(
        summary
    )
    assert public["private_summary_sha256"] == digest(output / "summary.json")
    assert count == summary["executed_predictions"] + summary["reused_predictions"] == 14912
    assert reused == summary["reused_predictions"]
    return dict(
        status="PASS_SAVED_STRESS_CONSISTENCY",
        scored_rows=count - failures,
        failed_rows=failures,
        retained_intervals_recomputed=intervals,
        identical_input_rows_reused=reused,
        runs=64,
        paired_contrasts=56,
        subjects=15,
        meals=233,
        fold_weights_unchanged=12,
        promotion=False,
        independent_confirmation=False,
        protocol_sha256=summary["protocol_sha256"],
        private_summary_sha256=public["private_summary_sha256"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("parent", type=Path)
    args = parser.parse_args()
    result = validate(args.output, args.parent)
    write(ROOT / "docs/testing/uom-missingness-validation.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
