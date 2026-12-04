"""Native, hash-anchored offline packages. Never application-admitted artifacts."""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import re

import numpy as np

from research.evaluation.uom_retrospective import LEVELS, VERSION, features
from research.models.adapters.base import CovariateSeries, ForecastRequest, TimePoint
from research.models.adapters.metabonet_tabular import horizon_matrix

ROOT = Path(__file__).resolve().parents[2]
FORMAT = "glycolens-staged-context-1"
COUNTS = dict(C0=30, C1=49, C2=51, C3=57)
BLOCKERS = (
    "RETROSPECTIVE_FOLD_ONLY",
    "NO_UNTOUCHED_INDEPENDENT_CONFIRMATION",
    "AMBIGUOUS_SOURCE_BASAL_UNITS",
    "FOUR_SUBJECT_CALIBRATION",
    "NO_VALIDATED_APPLICATION_INPUT_MAPPING",
)
FILES = {"booster.txt": 32_000_000, "calibration.json": 16384, "contract.json": 65536}
SHA = re.compile(r"[a-f0-9]{64}")
NUTRIENTS = ("meal_carbohydrates", "meal_protein", "meal_fat", "meal_fiber")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate package JSON key")
        result[key] = value
    return result


def _json(raw):
    def invalid(value):
        raise ValueError("nonfinite package JSON")

    value = json.loads(raw, object_pairs_hook=_pairs, parse_constant=invalid)
    if not isinstance(value, dict):
        raise ValueError("package object required")
    return value


def _identity(context, fold):
    if context not in LEVELS or type(fold) is not int or fold not in range(3):
        raise ValueError("explicit context and outer fold required")


def authored_request(context, *, missing=False, zero=False, trajectory=0):
    """Handwritten formula only; no clinical row is used as a fixture."""
    if context not in LEVELS:
        raise ValueError("context required")
    origin = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
    history = tuple(
        TimePoint(
            origin - timedelta(minutes=i * 5),
            120 + 0.2 * i + 5 * math.sin(i / 5 + trajectory) - 5 * math.sin(trajectory),
        )
        for i in reversed(range(24))
    )
    past = (
        ()
        if context == "C0" or missing
        else (
            CovariateSeries(
                "insulin_bolus", (TimePoint(origin - timedelta(minutes=20), 0 if zero else 2),), "U"
            ),
            CovariateSeries(
                "insulin_basal_kind_R",
                (TimePoint(origin - timedelta(minutes=60), 0 if zero else 0.8),),
                "source_U_or_U_per_hour",
            ),
        )
    )
    needed = NUTRIENTS if context == "C3" else NUTRIENTS[:1] if context == "C2" else ()
    known = (
        ()
        if missing
        else tuple(
            CovariateSeries(name, (TimePoint(origin, 0 if zero else value),), "g")
            for name, value in zip(needed, (40, 12, 8, 3))
        )
    )
    return ForecastRequest(history, past_covariates=past, known_covariates=known)


def _unit(name):
    if name.endswith("_present") or name.endswith("_count"):
        return "indicator" if name.endswith("_present") else "count"
    if name.endswith("_minutes"):
        return "minutes"
    if name.startswith("basal_"):
        return "source_U_or_U_per_hour"
    if name.startswith("bolus_"):
        return "U"
    if name.startswith("meal_"):
        return "g"
    return "mg/dL/minute" if name == "glucose_slope30" else "mg/dL"


def contract_for(context):
    if context not in LEVELS:
        raise ValueError("context required")
    _, names = features(authored_request(context), context)
    paths = [
        Path(__file__),
        ROOT / "research/evaluation/uom_retrospective.py",
        ROOT / "research/models/adapters/metabonet_tabular.py",
    ]
    return dict(
        feature_version=VERSION,
        context=context,
        history_samples=24,
        frequency_minutes=5,
        prediction_length=24,
        insulin_lookback_minutes=360,
        target_unit="mg/dL",
        glucose_order="oldest_to_origin; lag columns are deviations from origin glucose",
        prediction_transform="predicted_delta_plus_origin_glucose",
        estimator_extra_column="horizon_step/24 appended last, steps 1..24",
        source_clock="relative_grid; source timezone not established",
        missing_policy="NaN for unavailable values; presence=0; observed zero remains zero/presence=1; never impute a dose or integrate basal",
        features=[dict(name=n, unit=_unit(n)) for n in names],
        implementation_sha256={
            p.relative_to(ROOT).as_posix(): sha(p.read_bytes().replace(b"\r\n", b"\n"))
            for p in paths
        },
    )


def _calibration(value):
    expected = {
        "nominal_coverage",
        "calibration_subjects",
        "representative_meals",
        "rank",
        "marginal_radii",
        "max_curve_radius",
        "method",
        "transfer_validated",
    }
    if not isinstance(value, dict) or set(value) != expected:
        raise ValueError("calibration schema differs")
    if (
        value["nominal_coverage"] != 0.8
        or value["transfer_validated"] is not False
        or value["method"] != "separate_participant_representatives"
    ):
        raise ValueError("calibration provenance differs")
    if any(
        type(value[k]) is not int or value[k] != 4
        for k in ("calibration_subjects", "representative_meals", "rank")
    ):
        raise ValueError("four retrospective calibration subjects required")
    radii = value["marginal_radii"]

    def numeric(v):
        return type(v) in (int, float) and math.isfinite(v) and v >= 0

    if (
        not isinstance(radii, list)
        or len(radii) != 24
        or not all(numeric(v) for v in radii)
        or not numeric(value["max_curve_radius"])
        or value["max_curve_radius"] < max(radii)
    ):
        raise ValueError("finite ordered nonnegative calibration radii required")
    return value


def _provenance(value):
    if (
        not isinstance(value, dict)
        or set(value) != {"parent_summary_sha256", "source_model_sha256"}
        or any(not isinstance(v, str) or not SHA.fullmatch(v) for v in value.values())
    ):
        raise ValueError("source provenance digests required")


def write_package(directory, *, context, fold, model_bytes, calibration, provenance):
    _identity(context, fold)
    _calibration(calibration)
    _provenance(provenance)
    if (
        not isinstance(model_bytes, bytes)
        or len(model_bytes) > FILES["booster.txt"]
        or sha(model_bytes) != provenance["source_model_sha256"]
    ):
        raise ValueError("model bytes differ from source provenance")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    content = {
        "booster.txt": model_bytes,
        "calibration.json": encoded(calibration),
        "contract.json": encoded(contract_for(context)),
    }
    manifest = dict(
        format_version=FORMAT,
        model_id="uom_lightgbm_retrospective_fold",
        feature_version=VERSION,
        context=context,
        fold=fold,
        history_samples=24,
        feature_count=COUNTS[context],
        usage="offline_validation_only",
        app_admitted=False,
        blockers=list(BLOCKERS),
        lightgbm_version="4.6.0",
        provenance=provenance,
        files={n: sha(raw) for n, raw in content.items()},
    )
    for name, raw in content.items():
        (directory / name).write_bytes(raw)
    raw = encoded(manifest)
    (directory / "manifest.json").write_bytes(raw)
    return sha(raw)


def _checked(directory, name, digest, maximum):
    if not isinstance(digest, str) or not SHA.fullmatch(digest):
        raise ValueError("trusted file digest required")
    try:
        path = (directory / name).resolve(strict=True)
        if (
            not path.is_relative_to(directory)
            or not path.is_file()
            or path.stat().st_size > maximum
        ):
            raise ValueError("package path or size differs")
        raw = path.read_bytes()
    except OSError:
        raise ValueError("package file unavailable") from None
    if len(raw) > maximum or sha(raw) != digest:
        raise ValueError("package digest or size differs")
    return raw


@dataclass(frozen=True)
class StagedPrediction:
    median: tuple[float, ...]
    lower: tuple[float, ...]
    upper: tuple[float, ...]
    max_curve_radius: float


class StagedContextModel:
    """Deliberately not an application ForecastModelAdapter or registry entry."""

    def __init__(self, booster, context, calibration, manifest_sha256):
        self._booster = booster
        self.context = context
        self._calibration = calibration
        self.manifest_sha256 = manifest_sha256

    def fit(self, *args, **kwargs):
        raise ValueError("staged inference cannot fit weights")

    def encode(self, request):
        if (
            not isinstance(request, ForecastRequest)
            or len(request.target_history) != 24
            or request.frequency_minutes != 5
            or request.prediction_length != 24
        ):
            raise ValueError("fixed two-hour/five-minute grid required")
        if (
            len(request.past_covariates) > 42
            or sum(len(s.points) for s in request.past_covariates) > 4096
        ):
            raise ValueError("bounded recorded observations required")
        for s in request.past_covariates:
            unit = (
                "U"
                if s.name == "insulin_bolus"
                else "source_U_or_U_per_hour"
                if re.fullmatch(r"insulin_basal_kind_[A-Za-z0-9_-]{1,40}", s.name)
                else None
            )
            if (
                self.context == "C0"
                or unit is None
                or s.unit != unit
                or any(
                    p.value < 0
                    or not 0 <= (request.context_end - p.timestamp).total_seconds() <= 21600
                    for p in s.points
                )
            ):
                raise ValueError("source insulin channel/unit/lookback differs")
        needed = (
            NUTRIENTS if self.context == "C3" else NUTRIENTS[:1] if self.context == "C2" else ()
        )
        known = {s.name: s for s in request.known_covariates}
        if any(
            n not in needed
            or s.unit != "g"
            or len(s.points) != 1
            or s.points[0].timestamp != request.context_end
            or s.points[0].value < 0
            for n, s in known.items()
        ):
            raise ValueError("source nutrient context/unit/origin differs")
        # Temporary placeholders satisfy the original fixed schema builder.
        # Every unavailable value is converted to NaN/presence=0 before inference.
        full = tuple(
            known.get(n) or CovariateSeries(n, (TimePoint(request.context_end, 0),), "g")
            for n in needed
        )
        values, names = features(replace(request, known_covariates=full), self.context)
        for n in needed:
            if n not in known:
                values[names.index(n + "_g")] = np.nan
                values[names.index(n + "_present")] = 0
        return values, names

    def predict(self, request):
        values, _ = self.encode(request)
        delta = np.asarray(
            self._booster.predict(horizon_matrix(values[None, :]), num_threads=2), dtype=float
        )
        if delta.shape != (24,) or not np.isfinite(delta).all():
            raise ValueError("native prediction shape/values differ")
        median = delta + request.target_history[-1].value
        radii = np.asarray(self._calibration["marginal_radii"])
        if not all(np.isfinite(v).all() for v in (median, median - radii, median + radii)):
            raise ValueError("finite forecast endpoints required")
        return StagedPrediction(
            tuple(median),
            tuple(median - radii),
            tuple(median + radii),
            self._calibration["max_curve_radius"],
        )


def load_staged_package(directory, manifest_sha256, *, context, fold, offline_validation):
    if offline_validation is not True:
        raise ValueError("offline validation only; package is quarantined from applications")
    _identity(context, fold)
    directory = Path(directory).resolve(strict=True)
    manifest = _json(_checked(directory, "manifest.json", manifest_sha256, 32768))
    expected = dict(
        format_version=FORMAT,
        model_id="uom_lightgbm_retrospective_fold",
        feature_version=VERSION,
        context=context,
        fold=fold,
        history_samples=24,
        feature_count=COUNTS[context],
        usage="offline_validation_only",
        app_admitted=False,
        blockers=list(BLOCKERS),
        lightgbm_version="4.6.0",
    )
    if set(manifest) != set(expected) | {"provenance", "files"} or any(
        manifest.get(k) != v or type(manifest.get(k)) is not type(v) for k, v in expected.items()
    ):
        raise ValueError("staged manifest identity/admission differs")
    _provenance(manifest["provenance"])
    if not isinstance(manifest["files"], dict) or set(manifest["files"]) != set(FILES):
        raise ValueError("package file allowlist differs")
    content = {n: _checked(directory, n, manifest["files"][n], limit) for n, limit in FILES.items()}
    if sha(content["booster.txt"]) != manifest["provenance"]["source_model_sha256"]:
        raise ValueError("packaged model differs from original")
    if _json(content["contract.json"]) != contract_for(context):
        raise ValueError("feature contract/implementation differs")
    calibration = _calibration(_json(content["calibration.json"]))
    import lightgbm

    if lightgbm.__version__ != "4.6.0":
        raise ValueError("native dependency version differs")
    booster = lightgbm.Booster(model_str=content["booster.txt"].decode("utf-8"))
    if booster.num_feature() != COUNTS[context] + 1:
        raise ValueError("native feature dimension differs")
    return StagedContextModel(booster, context, calibration, manifest_sha256)
