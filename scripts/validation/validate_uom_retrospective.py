"""Read private study outputs; publish only an aggregate consistency receipt."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(output):
    frozen = read(output / "frozen-protocol.json")
    summary = read(output / "summary.json")
    records = read(output / "private-event-records.json")
    roles = read(output / "private-subject-roles.json")["roles"]
    for path, expected in frozen["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    seen = []
    for role in roles:
        a, b, c = (set(role[k]) for k in ("fit", "calibration", "test"))
        assert not (a & b or a & c or b & c)
        seen.extend(c)
    assert len(seen) == len(set(seen)) == 15
    reference = records["persistence"]
    expected_keys = {(r["participant_id"], r["event_id"]) for r in reference}
    assert len(reference) == len(expected_keys) == 233
    scored = 0
    intervals_checked = 0
    for name, rows in records.items():
        assert {(r["participant_id"], r["event_id"]) for r in rows} == expected_keys
        assert len(rows) == 233
        by_person = {}
        for row in rows:
            if row["prediction"] is None:
                assert row["error_type"] and not row["metrics"] and not row["interval"]
                continue
            y, p = (np.asarray(row[k]) for k in ("truth", "prediction"))
            errors = abs(y - p)
            assert len(errors) == 24 and np.isfinite(errors).all()
            assert np.isclose(row["metrics"]["mae"], errors.mean())
            assert np.isclose(row["metrics"]["rmse"], np.sqrt((errors**2).mean()))
            assert np.isclose(row["metrics"]["within_10"], (errors <= 10).mean())
            for minute in (30, 60, 120):
                assert row["metrics"][f"absolute_error_{minute}"] == errors[minute // 5 - 1]
            by_person.setdefault(row["participant_id"], []).append(float(errors.mean()))
            scored += 1
            fold = next(i for i, r in enumerate(roles) if row["participant_id"] in r["test"])
            if name.startswith("lightgbm_"):
                calibration = summary["folds"][fold]["profiles"][name.split("_")[1]]
                if calibration["calibration_available"]:
                    radius = np.asarray(calibration["marginal_radii"])
                    inside = (p - radius <= y) & (y <= p + radius)
                    assert np.isclose(row["interval"]["point_coverage"], inside.mean())
                    assert row["interval"]["whole_curve_coverage"] == float(inside.all())
                    assert np.isclose(row["interval"]["mean_width"], (radius * 2).mean())
                    assert row["interval"]["max_curve_band_coverage"] == float(
                        (errors <= calibration["max_curve_radius"]).all()
                    )
                    intervals_checked += 1
                else:
                    assert not row["interval"]
        assert len(by_person) == summary["runs"][name]["participant_count"]
        assert np.isclose(
            mean(mean(v) for v in by_person.values()),
            summary["runs"][name]["participant_macro"]["mae"],
        )
    public = read(ROOT / "frontend/src/features/context-comparison/uom-retrospective-results.json")
    from research.pipelines.export_uom_retrospective import public_summary

    assert {k: v for k, v in public.items() if k != "private_summary_sha256"} == public_summary(
        summary
    )
    assert (
        public["private_summary_sha256"]
        == hashlib.sha256((output / "summary.json").read_bytes()).hexdigest()
    )
    return dict(
        status="PASS_AGGREGATE_CONSISTENCY",
        independent_confirmation=False,
        source_hashes_checked=len(frozen["source_sha256"]),
        models=len(records),
        scored_forecasts=scored,
        lightgbm_interval_forecasts_recomputed=intervals_checked,
        disjoint_outer_folds=len(roles),
        participants=15,
        meals=233,
        native_chronos_bounds="scored by tested runner; raw endpoints not retained for this independent recomputation",
        private_summary_sha256=public["private_summary_sha256"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = validate(args.output)
    (ROOT / "docs/testing/uom-retrospective-validation.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result))


if __name__ == "__main__":
    main()
