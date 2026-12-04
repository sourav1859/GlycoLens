"""Aggregate-only evidence audit. No outcome reader, role creation or admission."""

from collections import Counter, defaultdict
import hashlib
import json


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("nonnegative integer metadata count required")
    return value


def load_evidence(root, specification):
    root = root.resolve()
    boundary = root / "artifacts/evaluation-results"
    allowed_names = {"audit.json", "subject-manifest.json", "frozen-protocol.json"}
    values, receipts = {}, {}
    for name, entry in specification.items():
        if set(entry) != {"path", "sha256"}:
            raise ValueError("strict evidence path/hash required")
        path = (root / entry["path"]).resolve()
        if not path.is_relative_to(boundary):
            raise ValueError("evidence must remain in ignored metadata directory")
        if path.name not in allowed_names:
            raise ValueError("unapproved metadata filename")
        if path.stat().st_size > 5 * 1024 * 1024:
            raise ValueError("metadata size limit exceeded")
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != entry["sha256"]:
            raise ValueError("evidence hash differs from pinned qualification protocol")
        values[name] = json.loads(raw)
        receipts[name] = {"path": path.relative_to(root).as_posix(), "sha256": digest}
    return values, receipts


def assess_candidates(manifest, intake, preparation):
    if (
        intake["audit_version"] != "metabonet_preflight_v1"
        or preparation["version"] != "metabonet_phase2_v1"
    ):
        raise ValueError("unsupported evidence versions")
    train_file = intake["files"]["train.parquet"]
    if train_file["sha256"] != preparation["inputs"]["train.parquet"]["sha256"]:
        raise ValueError("intake and preparation reference different training bytes")
    assignments = manifest["all_development_assignments"]
    keys, raw_keys = set(), set()
    for row in assignments:
        key, raw_key = (row["source"], row["sid"]), (row["source"], str(row["id"]))
        if key in keys or raw_key in raw_keys:
            raise ValueError("duplicate source-qualified metadata identity")
        keys.add(key)
        raw_keys.add(raw_key)
        if type(row["selected"]) is not bool or row["split"] not in {
            "train",
            "validation",
            "calibration",
        }:
            raise ValueError("strict development assignment required")
        if _count(row["rows"]) == 0 or row["first_ns"] > row["last_ns"]:
            raise ValueError("invalid metadata population/time range")
    selected_keys = {(r["source"], r["sid"]) for r in assignments if r["selected"]}
    if selected_keys != {(r["source"], r["sid"]) for r in manifest["development"]}:
        raise ValueError("selected metadata differs from development manifest")
    candidates = [r for r in assignments if not r["selected"]]
    references = manifest["development"] + manifest["primary_test"] + manifest["source_test"]
    reference_keys = {(r["source"], r["sid"]) for r in references}
    reference_raw = {(r["source"], str(r["id"])) for r in references}
    if any(
        (r["source"], r["sid"]) in reference_keys or (r["source"], str(r["id"])) in reference_raw
        for r in candidates
    ):
        raise ValueError("candidate overlaps selected or reserved source identity")

    populations = defaultdict(list)
    for row in assignments:
        populations[row["source"]].append(row)
    profiles = {}
    for profile in intake["training_cohort_profiles"]:
        source = profile["cohort"]
        if source in profiles:
            raise ValueError("duplicate intake source profile")
        profiles[source] = profile
    exposure_sources = []
    for source, rows in sorted(populations.items()):
        profile = profiles.get(source)
        if profile is None:
            continue
        if _count(profile["participants"]) != len(rows) or _count(profile["rows"]) != sum(
            r["rows"] for r in rows
        ):
            raise ValueError("intake source population does not match assignment metadata")
        # Four numeric partitions account for every source row. Presence of a
        # CGM aggregate establishes numeric access, not model-fitting exposure.
        partitions = [
            "CGM_" + suffix for suffix in ("positive", "zero", "negative", "missing_or_nonfinite")
        ]
        if not all(key in profile for key in partitions):
            continue
        if sum(_count(profile[key]) for key in partitions) != profile["rows"]:
            raise ValueError("numeric profile does not cover the complete source population")
        exposure_sources.append(source)
    exposed = sum(r["source"] in exposure_sources for r in candidates)
    candidate_raw_sources = defaultdict(set)
    reference_raw_sources = defaultdict(set)
    for row in candidates:
        candidate_raw_sources[str(row["id"])].add(row["source"])
    for row in references:
        reference_raw_sources[str(row["id"])].add(row["source"])
    columns = {r["name"] for r in train_file["schema"]}
    required = {
        "C0": {"CGM"},
        "C1": {"CGM", "basal", "bolus"},
        "C2": {"CGM", "basal", "bolus", "carbs"},
        "C3": {"CGM", "basal", "bolus", "carbs", "protein", "fat", "fiber"},
    }
    return {
        "schema_version": "context-data-qualification-1",
        "status": "BLOCKED_FOR_FRESH_CONFIRMATION",
        "candidate_count": len(candidates),
        "candidate_source_split_counts": dict(
            sorted(Counter(f"{r['source']}:{r['split']}" for r in candidates).items())
        ),
        "prior_numeric_aggregate_exposure_count": exposed,
        "prior_numeric_aggregate_exposure_sources": exposure_sources,
        "unverified_historical_access_count": len(candidates) - exposed,
        "strict_unopened_confirmation_count": 0,
        "independent_evaluation_allowed": False,
        "new_model_training_admitted": False,
        "weights_trained_on_all_candidates": "NOT_ESTABLISHED_BY_THIS_AUDIT",
        "publisher_training_metadata_membership_count": sum(
            r["sid"] in manifest["publisher_training_sids"] for r in candidates
        ),
        "candidate_bare_ids_reused_across_sources": sum(
            len(s) > 1 for s in candidate_raw_sources.values()
        ),
        "candidate_bare_ids_also_in_other_reference_sources": sum(
            any(t != s for t in reference_raw_sources.get(raw, ()) for s in sources)
            for raw, sources in candidate_raw_sources.items()
        ),
        "cross_source_identity_status": "UNVERIFIED_NO_PERSON_EQUIVALENCE_INFERRED",
        "rights_status": "SOURCE_AND_RELEASE_PERMISSION_EVIDENCE_REQUIRED",
        "source_schema_support": {
            level: channels <= columns for level, channels in required.items()
        },
        "missing_C3_columns": sorted(required["C3"] - columns),
        "schema_presence_is_not_subject_window_or_coverage_qualification": True,
        "new_candidate_values_read": False,
        "candidate_roles_frozen": False,
        "app_or_pilot_changed": False,
        "limitation": "Prior source-wide aggregate access violates the current literal unopened gate; it does not establish individual fitting exposure or universal statistical unusability.",
        "next_action": "Obtain qualified unexposed data and rights/identity/access evidence before fresh confirmation. Any revised aggregate-QA policy needs a separately reviewed frozen protocol.",
    }
