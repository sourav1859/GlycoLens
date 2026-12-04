"""Authored metadata oracles; never open a research value or infer a licence."""

from copy import deepcopy
import hashlib
import json

import pytest

from research.evaluation.data_qualification import assess_candidates, load_evidence
from scripts.research import qualify_context_data as delivery


def evidence():
    def row(source, identity, selected):
        return dict(
            source=source,
            id=identity,
            sid=source + identity,
            selected=selected,
            split="train",
            rows=10,
            first_ns=0,
            last_ns=9,
        )

    assignments = [
        row("Loop", "selected", True),
        row("Loop", "candidate", False),
        row("ReplaceBG", "candidate", False),
    ]
    manifest = dict(
        all_development_assignments=assignments,
        development=assignments[:1],
        primary_test=[],
        source_test=[],
        publisher_training_sids=[r["sid"] for r in assignments],
    )
    file = dict(sha256="a" * 64, schema=[{"name": c} for c in ("CGM", "basal", "bolus", "carbs")])
    profiles = []
    for source, count in (("Loop", 2), ("ReplaceBG", 1)):
        profile = dict(cohort=source, participants=count, rows=count * 10)
        for channel in ("CGM", "carbs", "basal", "bolus", "insulin"):
            profile.update(
                {
                    channel + "_positive": count * 10,
                    channel + "_zero": 0,
                    channel + "_negative": 0,
                    channel + "_missing_or_nonfinite": 0,
                }
            )
        profiles.append(profile)
    audit = dict(
        audit_version="metabonet_preflight_v1",
        files={"train.parquet": file},
        training_cohort_profiles=profiles,
    )
    preparation = dict(
        version="metabonet_phase2_v1", inputs={"train.parquet": {"sha256": "a" * 64}}
    )
    return manifest, audit, preparation


def test_full_source_numeric_profile_is_prior_access_even_for_unselected_candidates():
    result = assess_candidates(*evidence())
    assert result["candidate_count"] == result["prior_numeric_aggregate_exposure_count"] == 2
    assert result["strict_unopened_confirmation_count"] == 0
    assert result["weights_trained_on_all_candidates"] == "NOT_ESTABLISHED_BY_THIS_AUDIT"
    assert result["source_schema_support"]["C2"] is True
    assert result["source_schema_support"]["C3"] is False
    assert not result["independent_evaluation_allowed"]
    assert "Loopcandidate" not in json.dumps(result)


def test_missing_numeric_profile_is_unknown_access_not_a_fresh_holdout():
    manifest, audit, preparation = evidence()
    audit["training_cohort_profiles"] = []
    result = assess_candidates(manifest, audit, preparation)
    assert result["prior_numeric_aggregate_exposure_count"] == 0
    assert result["unverified_historical_access_count"] == 2
    assert result["strict_unopened_confirmation_count"] == 0


@pytest.mark.parametrize(
    "change",
    [
        "input_hash",
        "population",
        "rows",
        "numeric_partition",
        "duplicate",
        "overlap",
        "selected_type",
    ],
)
def test_mismatched_or_ambiguous_evidence_fails_closed(change):
    manifest, audit, preparation = deepcopy(evidence())
    if change == "input_hash":
        preparation["inputs"]["train.parquet"]["sha256"] = "b" * 64
    if change == "population":
        audit["training_cohort_profiles"][0]["participants"] += 1
    if change == "rows":
        audit["training_cohort_profiles"][0]["rows"] += 1
    if change == "numeric_partition":
        audit["training_cohort_profiles"][0]["CGM_zero"] = 1
    if change == "duplicate":
        manifest["all_development_assignments"].append(manifest["all_development_assignments"][0])
    if change == "overlap":
        manifest["primary_test"] = [manifest["all_development_assignments"][1]]
    if change == "selected_type":
        manifest["all_development_assignments"][1]["selected"] = "false"
    with pytest.raises(ValueError):
        assess_candidates(manifest, audit, preparation)


def test_bare_id_collision_is_caution_without_claiming_same_person():
    result = assess_candidates(*evidence())
    assert result["candidate_bare_ids_reused_across_sources"] == 1
    assert result["cross_source_identity_status"] == "UNVERIFIED_NO_PERSON_EQUIVALENCE_INFERRED"
    assert result["rights_status"] == "SOURCE_AND_RELEASE_PERMISSION_EVIDENCE_REQUIRED"


def test_loader_pins_exact_json_bytes_and_rejects_path_escape(tmp_path):
    directory = tmp_path / "artifacts/evaluation-results/audit"
    directory.mkdir(parents=True)
    path = directory / "audit.json"
    path.write_text('{"authored":true}', encoding="utf-8")
    spec = {
        "metadata": {
            "path": "artifacts/evaluation-results/audit/audit.json",
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    }
    assert load_evidence(tmp_path, spec)[0] == {"metadata": {"authored": True}}
    path.write_text('{"authored":false}', encoding="utf-8")
    with pytest.raises(ValueError, match="hash"):
        load_evidence(tmp_path, spec)
    spec["metadata"]["path"] = "artifacts/evaluation-results/../../../outside.json"
    with pytest.raises(ValueError, match="metadata directory"):
        load_evidence(tmp_path, spec)


def test_loader_never_opens_raw_candidate_or_prediction_paths(tmp_path):
    spec = {"manifest": {"path": "data/raw/metabonet/train.parquet", "sha256": "a" * 64}}
    with pytest.raises(ValueError, match="metadata directory"):
        load_evidence(tmp_path, spec)
    spec["manifest"]["path"] = "artifacts/evaluation-results/private-event-records.json"
    with pytest.raises(ValueError, match="metadata filename"):
        load_evidence(tmp_path, spec)


def test_report_is_new_aggregate_only_and_cannot_overwrite_evidence(tmp_path, monkeypatch):
    directory = tmp_path / "artifacts/evaluation-results/fixture"
    directory.mkdir(parents=True)
    specification = {}
    originals = {}
    for name, filename, value in zip(
        ("manifest", "intake", "preparation"),
        ("subject-manifest.json", "audit.json", "frozen-protocol.json"),
        evidence(),
    ):
        path = directory / filename
        raw = json.dumps(value).encode()
        path.write_bytes(raw)
        originals[path] = raw
        specification[name] = {
            "path": path.relative_to(tmp_path).as_posix(),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    config = tmp_path / "protocol.json"
    config.write_text(
        json.dumps(
            {
                "version": "context-data-qualification-1",
                "purpose": "metadata_and_retained_aggregate_access_audit_only",
                "evidence": specification,
            }
        )
    )
    monkeypatch.setattr(delivery, "ROOT", tmp_path)
    monkeypatch.setattr(delivery, "CONFIG", config)
    output = directory.parent / "new-audit"
    result = delivery.qualify(output)
    assert not result["independent_evaluation_allowed"] and not result["candidate_roles_frozen"]
    summary = (output / "qualification-summary.json").read_bytes()
    assert b"Loopcandidate" not in summary
    with pytest.raises(FileExistsError):
        delivery.qualify(output)
    assert (output / "qualification-summary.json").read_bytes() == summary
    assert all(path.read_bytes() == raw for path, raw in originals.items())
    with pytest.raises(ValueError, match="ignored evaluation directory"):
        delivery.qualify(tmp_path / "unsafe")
    assert not (tmp_path / "unsafe").exists()
