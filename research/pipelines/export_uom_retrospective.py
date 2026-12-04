"""Whitelist aggregate study fields for the read-only research UI."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "frontend/src/features/context-comparison/uom-retrospective-results.json"


def public_summary(summary):
    if (
        summary["status"] != "EXPLORATORY_RETROSPECTIVE_REUSED_DATA"
        or summary["independent_confirmation"] is not False
        or summary["app_promotion"] is not False
    ):
        raise ValueError("only explicitly retrospective non-promotion aggregates allowed")
    macro_fields = (
        "mae",
        "rmse",
        "within_10",
        "absolute_error_30",
        "absolute_error_60",
        "absolute_error_120",
    )
    interval_fields = (
        "point_coverage",
        "whole_curve_coverage",
        "mean_width",
        "coverage_30",
        "coverage_60",
        "coverage_120",
        "max_curve_band_coverage",
        "max_curve_band_width",
    )
    run_fields = ("success_count", "failure_count", "participant_count", "wall_p95_ms")
    paired_fields = (
        "paired_scored_events",
        "subjects",
        "macro_mae_delta",
        "simultaneous_family_95_ci",
        "failed_forecasts",
    )
    expected = {"persistence"} | {
        f"{model}_C{i}" for model in ("chronos", "lightgbm") for i in range(4)
    }
    if set(summary["runs"]) != expected:
        raise ValueError("all prespecified models and contexts required, including failures")
    return {
        "version": summary["version"],
        "status": summary["status"],
        "independent_confirmation": False,
        "app_promotion": False,
        "protocol_sha256": summary["protocol_sha256"],
        "subjects": summary["subjects"],
        "meals": summary["meals"],
        "eligible_meals": summary["eligibility"]["eligible_meals_before_cap"],
        "exclusions": summary["eligibility"]["exclusions"],
        "quarantined_subjects": summary["eligibility"]["quarantined_subjects"],
        "history_minutes": summary["history_minutes"],
        "insulin_history_minutes": summary["insulin_history_minutes"],
        "folds": [
            {
                k: fold[k]
                for k in (
                    "fold",
                    "fit_subjects",
                    "calibration_subjects",
                    "test_subjects",
                    "test_meals",
                )
            }
            for fold in summary["folds"]
        ],
        "runs": {
            name: {
                **{k: row[k] for k in run_fields},
                "metrics": {k: row["participant_macro"].get(k) for k in macro_fields},
            }
            for name, row in summary["runs"].items()
        },
        "intervals": {
            name: {
                "scored_events": row["scored_events"],
                "subjects": row["subjects"],
                "metrics": {k: row["metrics"].get(k) for k in interval_fields},
            }
            for name, row in summary["intervals"].items()
        },
        "paired": {
            name: {k: row.get(k) for k in paired_fields} for name, row in summary["paired"].items()
        },
        "wall_seconds": summary["wall_seconds"],
        "sampled_peak_process_rss_bytes": summary["sampled_peak_process_rss_bytes"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()
    content = args.summary.read_bytes()
    result = public_summary(json.loads(content))
    result["private_summary_sha256"] = hashlib.sha256(content).hexdigest()
    PUBLIC.write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8"
    )
    print("Published aggregate-only retrospective results; no row-level data or weights.")


if __name__ == "__main__":
    main()
