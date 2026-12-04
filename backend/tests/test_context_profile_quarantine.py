"""A staged research package cannot become an application model via config."""

import hashlib
import pytest
from fastapi import HTTPException

from backend.app.services.inference import registry
from backend.app.services.inference.context_comparisons import service
from research.models.staged_context_package import write_package


def test_staged_native_bytes_are_not_admitted_by_existing_registry(tmp_path, monkeypatch):
    model = b"authored placeholder, never constructed"
    digest = write_package(
        tmp_path / "package",
        context="C3",
        fold=0,
        model_bytes=model,
        calibration=dict(
            nominal_coverage=0.8,
            calibration_subjects=4,
            representative_meals=4,
            rank=4,
            marginal_radii=[10.0] * 24,
            max_curve_radius=20.0,
            method="separate_participant_representatives",
            transfer_validated=False,
        ),
        provenance=dict(
            parent_summary_sha256="a" * 64, source_model_sha256=hashlib.sha256(model).hexdigest()
        ),
    )
    monkeypatch.setenv("GLYCOLENS_LIGHTGBM_ENABLED", "true")
    monkeypatch.setenv("GLYCOLENS_LIGHTGBM_BUNDLE_DIR", str(tmp_path / "package"))
    monkeypatch.setenv("GLYCOLENS_LIGHTGBM_MANIFEST_SHA256", digest)
    monkeypatch.setenv("GLYCOLENS_CONTEXT_LIGHTGBM_DIAGNOSTIC", "true")
    monkeypatch.setattr(registry, "_CACHE", {})
    constructed = []
    monkeypatch.setattr("lightgbm.Booster", lambda **kwargs: constructed.append(kwargs))
    with pytest.raises(HTTPException) as blocked:
        registry.resolve_model("lightgbm")
    assert blocked.value.status_code == 503
    assert "no substitute model" in blocked.value.detail
    assert registry.model_capabilities()[1]["available"] is False
    with pytest.raises(HTTPException) as unknown:
        registry.resolve_model("lightgbm_profiles")
    assert unknown.value.status_code == 422
    ident, reason = service.checked_identity("lightgbm_profiles")
    assert (
        reason == "NO_ADMITTED_CONTEXT_PROFILE_ARTIFACTS"
        and ident["experiment"] == "trained_profiles"
    )
    assert not constructed
