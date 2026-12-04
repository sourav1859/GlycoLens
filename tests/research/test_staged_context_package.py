"""Authored-only package integrity/contracts; no dataset or artifact fixture."""

import hashlib
import json
from dataclasses import replace

import numpy as np
import pytest

from research.models.staged_context_package import (
    authored_request,
    contract_for,
    load_staged_package,
    write_package,
)


def calibration():
    return dict(
        nominal_coverage=0.8,
        calibration_subjects=4,
        representative_meals=4,
        rank=4,
        marginal_radii=[10.0] * 24,
        max_curve_radius=20.0,
        method="separate_participant_representatives",
        transfer_validated=False,
    )


def bundle(path, context="C3", fold=0):
    return write_package(
        path,
        context=context,
        fold=fold,
        model_bytes=b"authored native placeholder",
        calibration=calibration(),
        provenance={
            "parent_summary_sha256": "a" * 64,
            "source_model_sha256": hashlib.sha256(b"authored native placeholder").hexdigest(),
        },
    )


def anchor(path):
    return hashlib.sha256((path / "manifest.json").read_bytes()).hexdigest()


def rewrite(path, file, change):
    value = json.loads((path / file).read_text())
    change(value)
    (path / file).write_text(json.dumps(value))
    if file != "manifest.json":
        m = json.loads((path / "manifest.json").read_text())
        m["files"][file] = hashlib.sha256((path / file).read_bytes()).hexdigest()
        (path / "manifest.json").write_text(json.dumps(m))
    return anchor(path)


def test_unknown_trust_or_usage_never_loads_native_bytes(tmp_path, monkeypatch):
    digest = bundle(tmp_path / "package")
    calls = []
    monkeypatch.setattr("lightgbm.Booster", lambda **kw: calls.append(kw))
    for trust in ("", "0" * 64):
        with pytest.raises(ValueError):
            load_staged_package(
                tmp_path / "package", trust, context="C3", fold=0, offline_validation=True
            )
    with pytest.raises(ValueError, match="offline"):
        load_staged_package(
            tmp_path / "package", digest, context="C3", fold=0, offline_validation=False
        )
    assert not calls


@pytest.mark.parametrize(
    "file", ["booster.txt", "calibration.json", "contract.json", "manifest.json"]
)
def test_corrupt_bytes_rejected_before_native_construction(tmp_path, monkeypatch, file):
    path = tmp_path / "package"
    digest = bundle(path)
    (path / file).write_bytes(b"tampered")
    calls = []
    monkeypatch.setattr("lightgbm.Booster", lambda **kw: calls.append(kw))
    with pytest.raises(ValueError):
        load_staged_package(path, digest, context="C3", fold=0, offline_validation=True)
    assert not calls


@pytest.mark.parametrize(
    "mutation",
    [
        "context",
        "fold",
        "promotion",
        "family",
        "feature_order",
        "units",
        "calibration",
        "extra",
        "path",
    ],
)
def test_semantic_tampering_rejected_even_with_recomputed_hashes(tmp_path, monkeypatch, mutation):
    path = tmp_path / "package"
    bundle(path)
    if mutation == "feature_order":
        digest = rewrite(path, "contract.json", lambda c: c["features"].reverse())
    elif mutation == "units":
        digest = rewrite(path, "contract.json", lambda c: c["features"][0].update(unit="mmol/L"))
    elif mutation == "calibration":
        digest = rewrite(
            path, "calibration.json", lambda c: c.update(marginal_radii=[float("nan")] * 24)
        )
    else:
        values = {
            "context": {"context": "C2"},
            "fold": {"fold": 1},
            "promotion": {"app_admitted": True},
            "family": {"feature_version": "context_profiles_v1"},
            "extra": {"unexpected": True},
        }
        digest = rewrite(
            path,
            "manifest.json",
            lambda m: (
                m.update(values[mutation])
                if mutation != "path"
                else m["files"].update({"../outside.txt": "a" * 64})
            ),
        )
    calls = []
    monkeypatch.setattr("lightgbm.Booster", lambda **kw: calls.append(kw))
    with pytest.raises(ValueError):
        load_staged_package(path, digest, context="C3", fold=0, offline_validation=True)
    assert not calls


def test_loaded_readonly_contract_preserves_unknown_zero_and_signed_bounds(tmp_path, monkeypatch):
    class Booster:
        def __init__(self, **kw):
            assert kw == {"model_str": "authored native placeholder"}

        def num_feature(self):
            return 58

        def predict(self, matrix, **kw):
            assert matrix.shape == (24, 58)
            assert np.allclose(matrix[:, -1], np.arange(1, 25) / 24)
            return np.full(24, -115.0)

    monkeypatch.setattr("lightgbm.Booster", Booster)
    path = tmp_path / "package"
    digest = bundle(path)
    loaded = load_staged_package(path, digest, context="C3", fold=0, offline_validation=True)
    request = authored_request("C3", missing=True)
    result = loaded.predict(request)
    assert (
        result.median == (5.0,) * 24
        and result.lower == (-5.0,) * 24
        and result.upper == (15.0,) * 24
    )
    x, names = loaded.encode(request)
    assert np.isnan(x[names.index("meal_fat_g")]) and x[names.index("meal_fat_present")] == 0
    observed, _ = loaded.encode(authored_request("C3", zero=True))
    assert (
        observed[names.index("meal_fat_g")] == 0 and observed[names.index("meal_fat_present")] == 1
    )
    with pytest.raises(ValueError, match="fit"):
        loaded.fit()
    wrong = replace(
        request,
        frequency_minutes=10,
        target_history=tuple(
            replace(p, timestamp=request.context_end - (request.context_end - p.timestamp) * 2)
            for p in request.target_history
        ),
    )
    with pytest.raises(ValueError, match="grid"):
        loaded.predict(wrong)


def test_contracts_separate_context_schema_and_namespace():
    assert [len(contract_for(c)["features"]) for c in ("C0", "C1", "C2", "C3")] == [30, 49, 51, 57]
    for c in ("C0", "C1", "C2", "C3"):
        contract = contract_for(c)
        assert contract["history_samples"] == 24 and contract["insulin_lookback_minutes"] == 360
        assert all("calorie" not in f["name"] for f in contract["features"])


@pytest.mark.parametrize(
    "file", ["booster.txt", "calibration.json", "contract.json", "manifest.json"]
)
def test_missing_files_do_not_construct_a_model(tmp_path, monkeypatch, file):
    path = tmp_path / "package"
    digest = bundle(path)
    (path / file).unlink()
    calls = []
    monkeypatch.setattr("lightgbm.Booster", lambda **kw: calls.append(kw))
    with pytest.raises(ValueError):
        load_staged_package(path, digest, context="C3", fold=0, offline_validation=True)
    assert not calls


@pytest.mark.parametrize("case", ["duplicate_json", "oversize", "escaped_resolve", "version"])
def test_parser_path_size_and_dependency_guards(tmp_path, monkeypatch, case):
    path = tmp_path / "package"
    digest = bundle(path)
    if case == "duplicate_json":
        raw = (
            (path / "manifest.json")
            .read_text()
            .replace('"context": "C3",', '"context": "C3", "context": "C3",')
        )
        (path / "manifest.json").write_text(raw)
        digest = anchor(path)
    elif case == "oversize":
        from types import SimpleNamespace

        stat = type(path).stat
        monkeypatch.setattr(
            type(path),
            "stat",
            lambda p, *a, **kw: (
                SimpleNamespace(st_size=32_000_001, st_mode=0o100644)
                if p == path / "booster.txt"
                else stat(p, *a, **kw)
            ),
        )
    elif case == "escaped_resolve":
        resolved = type(path).resolve
        monkeypatch.setattr(
            type(path),
            "resolve",
            lambda p, *a, **kw: (
                tmp_path / "outside" if p == path / "booster.txt" else resolved(p, *a, **kw)
            ),
        )
    else:
        monkeypatch.setattr("lightgbm.__version__", "0.0.invalid")
    calls = []
    monkeypatch.setattr("lightgbm.Booster", lambda **kw: calls.append(kw))
    with pytest.raises(ValueError):
        load_staged_package(path, digest, context="C3", fold=0, offline_validation=True)
    assert not calls


@pytest.mark.parametrize(
    "case",
    [
        "bolus_rate",
        "negative_insulin",
        "old_insulin",
        "future_nutrient",
        "calories",
        "negative_nutrient",
        "c0_extra",
    ],
)
def test_input_unit_lookback_origin_and_context_guards_precede_inference(case):
    from types import SimpleNamespace
    from research.models.staged_context_package import StagedContextModel
    from research.models.adapters.base import CovariateSeries, TimePoint
    from datetime import timedelta

    calls = []
    model = StagedContextModel(
        SimpleNamespace(predict=lambda *a, **kw: calls.append(a)),
        "C0" if case == "c0_extra" else "C3",
        calibration(),
        "a" * 64,
    )
    request = authored_request("C3")
    if case in {"bolus_rate", "negative_insulin", "old_insulin"}:
        series = request.past_covariates[0]
        if case == "bolus_rate":
            series = replace(series, unit="U/h")
        if case == "negative_insulin":
            series = replace(series, points=(replace(series.points[0], value=-1),))
        if case == "old_insulin":
            series = replace(
                series,
                points=(
                    replace(
                        series.points[0], timestamp=request.context_end - timedelta(minutes=361)
                    ),
                ),
            )
        request = replace(request, past_covariates=(series,))
    elif case == "future_nutrient":
        request = replace(
            request,
            known_covariates=(
                replace(
                    request.known_covariates[0],
                    points=(TimePoint(request.context_end + timedelta(minutes=5), 10),),
                ),
            ),
        )
    elif case == "negative_nutrient":
        request = replace(
            request,
            known_covariates=(
                replace(request.known_covariates[0], points=(TimePoint(request.context_end, -1),)),
            ),
        )
    elif case == "calories":
        request = replace(
            request,
            known_covariates=request.known_covariates
            + (CovariateSeries("meal_calories", (TimePoint(request.context_end, 300),), "kcal"),),
        )
    with pytest.raises(ValueError):
        model.predict(request)
    assert not calls


def test_completion_recheck_requires_external_trust_before_native_load(tmp_path, monkeypatch):
    from scripts.validation.validate_context_profile_packages import verify

    (tmp_path / "complete.json").write_text('{"format_version":"untrusted"}')
    calls = []
    monkeypatch.setattr("lightgbm.Booster", lambda **kw: calls.append(kw))
    with pytest.raises(ValueError, match="digest"):
        verify(tmp_path, "0" * 64)
    with pytest.raises(ValueError, match="quarantine"):
        verify(tmp_path, hashlib.sha256((tmp_path / "complete.json").read_bytes()).hexdigest())
    assert not calls
