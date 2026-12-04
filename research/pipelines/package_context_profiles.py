"""Export twelve unchanged UOM fold weights into quarantined native packages."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from research.evaluation.uom_missingness import REGIMES, perturb, stress_features
from research.evaluation.uom_retrospective import LEVELS
from research.models.adapters.converters import (
    ContextConfiguration,
    meal_window_to_forecast_example,
)
from research.models.staged_context_package import (
    FORMAT,
    BLOCKERS,
    authored_request,
    load_staged_package,
    write_package,
)
from research.pipelines.run_uom_retrospective import (
    ROOT,
    digest,
    extract_source,
    source_rows,
    write,
)

CONFIG = ROOT / "config/context-profile-staging.json"
PUBLIC = ROOT / "docs/testing/context-profile-packaging-validation.json"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def checked_study(directory, expected):
    if digest(directory / "summary.json") != expected:
        raise ValueError("approved completed study required")
    frozen = read(directory / "frozen-protocol.json")
    for path, expected_hash in frozen["source_sha256"].items():
        if digest(ROOT / path) != expected_hash:
            raise ValueError("frozen study implementation changed")
    return frozen


def run(parent, stress, archive, output, evidence):
    started = perf_counter()
    parent, stress, output, evidence = (p.resolve() for p in (parent, stress, output, evidence))
    private = ROOT / "artifacts/evaluation-results"
    if (
        not parent.is_relative_to(private)
        or not stress.is_relative_to(private)
        or not evidence.is_relative_to(private)
        or not output.is_relative_to(ROOT / "artifacts/models/context-profile-staging")
    ):
        raise ValueError("new private staging/evaluation paths required")
    if output.exists() or evidence.exists():
        raise ValueError("refuse to overwrite a package or validation run")
    protocol = read(CONFIG)
    if (
        protocol["app_admitted"] is not False
        or protocol["refit"] is not False
        or protocol["recalibration"] is not False
        or tuple(protocol["contexts"]) != LEVELS
        or protocol["folds"] != [0, 1, 2]
        or protocol["format_version"] != FORMAT
        or protocol["parity_tolerance_mg_dl"] != 0.000001
    ):
        raise ValueError("reviewed non-promotion staging protocol required")
    original = checked_study(parent, protocol["parent_summary_sha256"])
    stress_freeze = checked_study(stress, protocol["stress_summary_sha256"])
    evidence.mkdir(parents=True, exist_ok=False)
    output.mkdir(parents=True, exist_ok=False)
    paths = [CONFIG, Path(__file__), ROOT / "research/models/staged_context_package.py"]
    freeze = dict(
        protocol=protocol,
        protocol_sha256=digest(CONFIG),
        source_sha256={p.relative_to(ROOT).as_posix(): digest(p) for p in paths},
        parent_source_sha256=original["source_sha256"],
        stress_source_sha256=stress_freeze["source_sha256"],
    )
    write(evidence / "frozen-protocol.json", freeze)
    models = {}
    anchors = {}
    source_hashes = {}
    from backend.app.services.inference.lightgbm_bundle import load_bundle

    for fold in range(3):
        for context in LEVELS:
            details = read(parent / f"fold-{fold}-{context}-frozen-model.json")
            source = parent / f"private-fold-{fold}-{context}.txt"
            if digest(source) != details["model_sha256"] or not details["calibration_available"]:
                raise ValueError("retained model/calibration unavailable or changed")
            key = f"fold-{fold}-{context}"
            source_hashes[key] = details["model_sha256"]
            calibration = dict(
                nominal_coverage=0.8,
                calibration_subjects=4,
                representative_meals=4,
                rank=4,
                marginal_radii=details["marginal_radii"],
                max_curve_radius=details["max_curve_radius"],
                method="separate_participant_representatives",
                transfer_validated=False,
            )
            path = output / key
            anchor = write_package(
                path,
                context=context,
                fold=fold,
                model_bytes=source.read_bytes(),
                calibration=calibration,
                provenance=dict(
                    parent_summary_sha256=protocol["parent_summary_sha256"],
                    source_model_sha256=details["model_sha256"],
                ),
            )
            anchors[key] = anchor
            try:
                load_bundle(path, anchor)
            except ValueError:
                pass
            else:
                raise ValueError("legacy application loader admitted a staged package")
            first = load_staged_package(
                path, anchor, context=context, fold=fold, offline_validation=True
            )
            second = load_staged_package(
                path, anchor, context=context, fold=fold, offline_validation=True
            )
            for kwargs in ({}, {"zero": True}, {"missing": True}, {"trajectory": 1}):
                request = authored_request(context, **kwargs)
                if first.predict(request) != second.predict(request):
                    raise ValueError("cold native reload parity failed")
            models[key] = second
    print(
        json.dumps(
            dict(stage="packaged_quarantined", packages=len(models), legacy_loader_rejections=12)
        ),
        flush=True,
    )
    source = extract_source(archive, evidence, original["protocol"])
    rows, roles, _ = source_rows(source, original["protocol"], evidence)
    if roles != read(parent / "private-subject-roles.json")["roles"]:
        raise ValueError("original participant roles changed")
    saved = read(stress / "private-event-records.json")
    indexed = {
        key: {r["event_id"]: r for r in values}
        for key, values in saved.items()
        if key.startswith("lightgbm_")
    }
    if len(rows) != 233 or {r["event"] for r in rows} != set(indexed["lightgbm_C0_observed"]):
        raise ValueError("original parity cohort changed")
    context_map = dict(zip(LEVELS, ContextConfiguration))
    compared = 0
    endpoint_values = 0
    maximum = 0.0
    features_checked = 0
    for fold, role in enumerate(roles):
        for row in (r for r in rows if r["person"] in role["test"]):
            for context in LEVELS:
                adapter = models[f"fold-{fold}-{context}"]
                request = meal_window_to_forecast_example(
                    row["window"], context=context_map[context]
                ).request
                for regime in REGIMES:
                    changed, _ = perturb(request, regime, row["event"])
                    x, names = adapter.encode(changed)
                    expected_x, expected_names, _ = stress_features(
                        request, regime, row["event"], context
                    )
                    if names != expected_names or not np.array_equal(x, expected_x, equal_nan=True):
                        raise ValueError("packaged missing-value feature representation differs")
                    features_checked += 1
                    expected = indexed[f"lightgbm_{context}_{regime}"][row["event"]]
                    if expected["participant_id"] != row["person"] or expected["truth"] != [
                        p.glucose_mg_dl for p in row["window"].target_cgm
                    ]:
                        raise ValueError("parity reference/cohort differs")
                    prediction = adapter.predict(changed)
                    for name in ("median", "lower", "upper"):
                        previous = expected["prediction" if name == "median" else name]
                        difference = float(
                            np.max(abs(np.asarray(getattr(prediction, name)) - previous))
                        )
                        maximum = max(maximum, difference)
                        if difference > protocol["parity_tolerance_mg_dl"]:
                            raise ValueError("saved-endpoint serialization parity failed")
                        endpoint_values += 24
                    if prediction.max_curve_radius != expected["max_curve_radius"]:
                        raise ValueError("whole-curve calibration identity differs")
                    compared += 1
        print(
            json.dumps(dict(stage="fold_parity_complete", fold=fold, parity_requests=compared)),
            flush=True,
        )
    for fold in range(3):
        for context in LEVELS:
            if (
                digest(parent / f"private-fold-{fold}-{context}.txt")
                != source_hashes[f"fold-{fold}-{context}"]
            ):
                raise ValueError("source weights changed during packaging")
    completion = dict(
        format_version=FORMAT,
        usage="offline_validation_only",
        app_admitted=False,
        protocol_sha256=freeze["protocol_sha256"],
        parent_summary_sha256=protocol["parent_summary_sha256"],
        stress_summary_sha256=protocol["stress_summary_sha256"],
        packages=anchors,
        maximum_endpoint_difference_mg_dl=maximum,
        parity_requests=compared,
    )
    write(output / "complete.json", completion)
    result = dict(
        status="PASS_QUARANTINED_PACKAGE_ENGINEERING",
        app_admitted=False,
        independent_confirmation=False,
        models_fitted=False,
        calibration_refitted=False,
        packages=12,
        contexts=list(LEVELS),
        native_cold_loads=24,
        authored_reload_requests=48,
        legacy_loader_rejections=12,
        source_weights_unchanged=12,
        cohort_subjects=15,
        cohort_meals=233,
        feature_vectors_checked=features_checked,
        saved_parity_requests=compared,
        saved_endpoint_values_compared=endpoint_values,
        maximum_endpoint_difference_mg_dl=maximum,
        blockers=list(BLOCKERS),
        protocol_sha256=freeze["protocol_sha256"],
        completion_sha256=digest(output / "complete.json"),
        wall_seconds=perf_counter() - started,
    )
    write(evidence / "summary.json", result)
    write(PUBLIC, result)
    print(json.dumps(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "stress", "archive", "output", "evidence"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    run(args.parent, args.stress, args.archive, args.output, args.evidence)


if __name__ == "__main__":
    main()
