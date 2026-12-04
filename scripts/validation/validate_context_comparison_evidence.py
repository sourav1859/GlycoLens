"""Validate evidence structure/local links, not scientific or human acceptance."""

from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]


def main():
    ledger_path = ROOT / "docs/testing/context-comparison-results.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    cases = ledger["cases"]
    assert len(cases) == 82 and len({c["id"] for c in cases}) == 82
    assert {r for c in cases for r in c["requirements"]} == {f"R{i:02}" for i in range(1, 17)}
    counts = Counter(c["status"] for c in cases)
    assert ledger["summary"] == {
        "total": 82,
        **{k: counts[k] for k in ("PASS", "PARTIAL", "FAIL", "BLOCKED", "WAIVED", "NOT_RUN")},
    }
    for case in cases:
        assert case["status"] in {"PASS", "PARTIAL", "FAIL", "BLOCKED", "WAIVED", "NOT_RUN"}
        assert (
            case["observed"]
            and case["evidence"]
            and case["required_variants_complete"] == (case["status"] == "PASS")
        )
        for target in case["evidence"]:
            assert (ledger_path.parent / target.split("#")[0]).is_file()
    for phase in ledger["phase_gates"]:
        subset = [c for c in cases if c["phase"] == phase["phase"]]
        assert (
            len(subset) == phase["count"]
            and dict(Counter(c["status"] for c in subset)) == phase["actual_counts"]
        )
    catalog = (ROOT / "docs/testing/context-comparison-test-cases.md").read_text(encoding="utf-8")
    catalog_ids = re.findall(r"^\| (CA-P\d-\d{3})\b", catalog, re.M)
    assert len(catalog_ids) == 82 and set(catalog_ids) == {c["id"] for c in cases}
    # Planned visual work is separate from the already executed core catalog.
    extension = ledger["visualization_extension"]
    visual_cases = extension["cases"]
    visual_ids = {f"CA-VIS-{i:03}" for i in range(1, 21)}
    assert len(visual_cases) == 20 and {c["id"] for c in visual_cases} == visual_ids
    visual_counts = Counter(c["status"] for c in visual_cases)
    assert extension["summary"] == {
        "total": 20,
        **{
            k: visual_counts[k] for k in ("PASS", "PARTIAL", "FAIL", "BLOCKED", "WAIVED", "NOT_RUN")
        },
    }
    tasks = {task["id"]: task for task in extension["tasks"]}
    task_sizes = {"VIS-ZOOM": 8, "VIS-COMPARE": 8, "VIS-BANDS": 4}
    assert set(tasks) == set(task_sizes)
    for task_id, task in tasks.items():
        expected_ids = {c["id"] for c in visual_cases if c["task"] == task_id}
        assert len(expected_ids) == task_sizes[task_id] and set(task["case_ids"]) == expected_ids
    for case in visual_cases:
        assert case["task"] in tasks and case["status"] in {
            "PASS",
            "PARTIAL",
            "FAIL",
            "BLOCKED",
            "WAIVED",
            "NOT_RUN",
        }
        assert all(
            case[field]
            for field in ("title", "fixture", "expected", "layer", "observed", "evidence")
        )
        assert set(case["requirements"]) <= {f"R{i:02}" for i in range(1, 17)}
        assert case["required_variants_complete"] == (case["status"] == "PASS")
        for target in case["evidence"]:
            assert (ledger_path.parent / target.split("#")[0]).is_file()
    if extension["status"] == "PLANNED_NOT_STARTED":
        assert visual_counts == {"NOT_RUN": 20}
        assert all(task["status"] == "PLANNED_NOT_STARTED" for task in tasks.values())
    if extension["status"] == "IMPLEMENTED_ACCEPTANCE_COMPLETE":
        assert visual_counts == {"PASS": 20}
        assert all(task["status"] == "IMPLEMENTED_ACCEPTANCE_COMPLETE" for task in tasks.values())
    completion = ledger.get("completion_cycle")
    if completion:
        assert completion["remaining_case_ids"] == [
            case["id"] for case in cases if case["status"] != "PASS"
        ]
        assert completion["additional_dataset"] == "UNAVAILABLE_USER_CONFIRMED"
    followup = ledger.get("exploratory_readiness_followup")
    if followup:
        assert followup["successful_predictions"] == followup["meals"] * followup["variants"]
        assert followup["subjects_with_eligible_windows"] <= followup["selected_subject_metadata"]
        assert followup["opened_role"] == "PREVIOUSLY_USED_VALIDATION"
        assert not any(
            followup[key]
            for key in (
                "candidate_or_test_outcomes_opened",
                "new_weights_fitted",
                "calibration_refitted",
                "app_promotion",
                "independent_confirmation",
                "pilot_expanded",
            )
        )
        assert all((ledger_path.parent / path).is_file() for path in followup["evidence"])
    qualification = ledger.get("data_qualification_followup")
    if qualification:
        assert (
            qualification["prior_numeric_aggregate_exposure_count"]
            <= qualification["candidate_count"]
        )
        assert qualification["strict_unopened_confirmation_count"] == 0
        assert not any(
            qualification[key]
            for key in (
                "bare_id_collision_proves_shared_person",
                "aggregate_access_proves_all_candidates_fitted",
                "new_candidate_measurements_read",
                "new_roles_frozen",
                "fresh_evaluation_started",
                "new_weights_fitted",
                "app_or_pilot_changed",
                "archive_clinical_csvs_opened",
            )
        )
        assert all((ledger_path.parent / path).is_file() for path in qualification["evidence"])
    retrospective = ledger.get("retrospective_uom_extension")
    if retrospective:
        assert retrospective["status"] == "COMPLETED_RETROSPECTIVE_NOT_PROMOTED"
        assert retrospective["successful_forecasts"] == 233 * 9
        assert retrospective["separately_fitted_lightgbm_contexts"] == ["C0", "C1", "C2", "C3"]
        assert not any(
            retrospective[k]
            for k in (
                "independent_confirmation",
                "new_models_admitted_to_app",
                "dexcom_expanded",
                "api_or_cloud_changed",
                "core_case_statuses_changed",
                "human_checks_reopened",
                "private_rows_or_weights_committed",
            )
        )
        assert all((ledger_path.parent / path).is_file() for path in retrospective["evidence"])
    stress = ledger.get("uom_missingness_extension")
    if stress:
        assert stress["status"] == "COMPLETED_RETROSPECTIVE_NO_REFIT"
        assert stress["scored_rows"] == 64 * 233
        assert (
            stress["executed_predictions"] + stress["reused_predictions"] == stress["scored_rows"]
        )
        assert stress["fold_weights_unchanged"] == 12
        assert not any(
            stress[k]
            for k in (
                "promotion",
                "independent_confirmation",
                "api_or_cloud_changed",
                "human_checks_reopened",
            )
        )
        assert all((ledger_path.parent / path).is_file() for path in stress["evidence"])
    packaging = ledger.get("context_profile_packaging_extension")
    if packaging:
        assert packaging["status"] == "PASS_QUARANTINED_PACKAGE_ENGINEERING"
        assert (
            packaging["packages"]
            == packaging["unchanged_source_weights"]
            == packaging["legacy_app_loader_rejections"]
            == 12
        )
        assert packaging["saved_parity_requests"] == 233 * 4 * 8
        assert packaging["endpoint_values_compared"] == packaging["saved_parity_requests"] * 24 * 3
        assert packaging["maximum_endpoint_difference_mg_dl"] == 0
        assert not any(
            packaging[k]
            for k in (
                "app_admitted",
                "independent_confirmation",
                "models_fitted",
                "calibration_refitted",
                "api_or_cloud_changed",
                "runtime_deployed",
                "human_checks_reopened",
            )
        )
        assert all((ledger_path.parent / path).is_file() for path in packaging["evidence"])
    local = ledger.get("local_engineering_hardening")
    if local:
        assert local["status"] == "LOCAL_ENGINEERING_COMPLETE_CHROME_LAUNCH_BLOCKED"
        assert local["focused_tests_passed"] == 71 and local["new_authored_tests"] == 36
        assert local["source_contract_tests"] == 28 and local["source_contract_assessment_only"]
        assert not any(
            local[k]
            for k in (
                "app_or_cloud_changed",
                "new_dataset_opened",
                "app_admission_changed",
                "human_checks_reopened",
                "core_statuses_changed",
                "off_device_recovery",
            )
        )
        assert all((ledger_path.parent / path).is_file() for path in local["evidence"])
        resources = json.loads(
            (ledger_path.parent / "context-resource-validation.json").read_text()
        )
        assert resources["network"] == "none" and resources["fresh_containers"] == 2
        for family, count in (("existing-seven", 42), ("quarantine-twelve", 72)):
            row = resources["families"][family]
            assert row["predictions"] == count and row["failed_predictions"] == 0
            assert row["resources"]["samples"] > 0
            assert row["resources"]["sampler_thread_stopped"] is True
            assert row["resources"]["kernel_cgroup_lifetime_peak_bytes"] > 0
            assert not any(
                row[k]
                for k in (
                    "provider_calls",
                    "database_calls",
                    "clinical_rows_read",
                    "models_fitted",
                    "app_admitted",
                )
            )
            assert all(t["repeated_median_max_difference"] <= 1e-6 for t in row["timings"].values())
        restored = json.loads(
            (ledger_path.parent / "context-local-restore-validation.json").read_text()
        )
        assert restored["sql_checks_before_and_after_restore"] == 43
        assert all(
            restored[k]
            for k in (
                "comparison_table_fingerprints_match",
                "backup_verified_before_restore",
                "fresh_independent_postgres_container",
                "application_reader_owner_readable",
                "application_reader_foreign_owner_denied",
                "concurrent_same_key_exactly_once",
                "concurrent_capacity_only_one_admitted",
            )
        )
        chrome = json.loads(
            (ledger_path.parent / "context-chrome-launch-validation.json").read_text()
        )
        assert chrome["status"] == local["installed_chrome_status"] == "BLOCKED_SPAWN_EACCES"
        assert chrome["app_assertions_executed"] == 0
    provider = ledger.get("provider_recovery_followup")
    if provider:
        assert provider["physical_telemetry_measured"] is True
        assert provider["chrome"] == "DEFERRED_BY_USER"
        assert (
            provider["new_tests_passed"] == 21
            and provider["combined_regression_tests_passed"] == 57
        )
        assert not any(
            provider[k]
            for k in (
                "managed_restore_executed",
                "off_device_copy",
                "provider_changes",
                "database_writes",
                "raw_rows_or_secrets_exported",
                "core_case_statuses_changed",
                "human_checks_reopened",
            )
        )
        assert all((ledger_path.parent / path).is_file() for path in provider["evidence"])
        audit = json.loads(
            (ledger_path.parent / "provider-recovery-readiness-validation.json").read_text()
        )
        assert (
            audit["metrics_http_status"] == 200
            and audit["data_filesystem"]["physical_snapshot_verified"]
        )
        assert audit["sql_snapshot"]["postgres_data_directory"].startswith(
            audit["data_filesystem"]["mountpoint"] + "/"
        )
        capacity = audit["application_capacity"]
        assert (
            capacity["additional_bytes"]
            == capacity["limit_bytes"]
            - capacity["counted_relation_bytes"]
            - capacity["pending_bytes"]
            - capacity["reserve_bytes"]
        )
        assert audit["wal_sql_metrics_difference_bytes"] <= 1
        assert audit["migration_versions_match"] and audit["migration_version_count"] == 33
        assert not audit["migration_body_equivalence_claimed"]
        assert audit["backup_catalog"]["status"] == "AUTHENTICATION_REQUIRED"
        assert not any(
            audit[k]
            for k in (
                "provider_changes",
                "database_writes",
                "raw_rows_or_secrets_exported",
                "backup_created",
                "off_device_copy",
                "managed_restore_executed",
                "whole_project_recovery_proven",
            )
        )
        preparation = json.loads(
            (ledger_path.parent / "managed-recovery-preparation-validation.json").read_text()
        )
        assert preparation["components"] == 11
        assert not any(
            preparation[k] for k in ("transfer_ready", "restore_ready", "recovery_complete")
        )
    visual_catalog_ids = re.findall(r"^\| (CA-VIS-\d{3})\b", catalog, re.M)
    assert len(visual_catalog_ids) == 20 and set(visual_catalog_ids) == visual_ids
    observed_run = ledger["observed_completed_comparison_review"]
    assert observed_run["accuracy_status"] == "NO_MATCHED_OUTCOME"
    assert observed_run["used_as_regression_fixture"] is False
    files = [
        ROOT / "docs/planning/GlycoLens_26_Context_Ablation_Comparison_Implementation.md",
        ROOT / "docs/testing/context-comparison-test-cases.md",
        ROOT / "docs/reports/context-comparison-implementation-2026-12-03.md",
        ROOT / "docs/reports/context-comparison-visualizations-2026-12-03.md",
        ROOT / "docs/reports/context-comparison-completion-2026-12-03.md",
        ROOT / "docs/reports/context-withholding-exploratory-2026-12-03.md",
        ROOT / "docs/reports/context-device-readiness-2026-12-03.md",
        ROOT / "docs/reports/context-data-qualification-2026-12-03.md",
        ROOT / "docs/reports/uom-retrospective-context-study-2026-12-04.md",
        ROOT / "docs/reports/uom-missing-input-study-2026-12-04.md",
        ROOT / "docs/reports/context-profile-packaging-2026-12-04.md",
        ROOT / "docs/reports/context-local-hardening-2026-12-04.md",
        ROOT / "docs/reports/provider-recovery-readiness-2026-12-04.md",
        ROOT / "docs/tooling/managed-project-recovery.md",
        ROOT / "docs/decisions/0034-quarantined-context-profile-packages.md",
        ROOT / "docs/decisions/0033-retrospective-uom-context-study.md",
        ROOT / "docs/decisions/0032-research-context-comparisons.md",
    ]
    checked = 0
    for file in files:
        text = file.read_text(encoding="utf-8")
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
            target = unquote(link.strip("<>").split("#")[0])
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            assert (file.parent / target).exists(), f"Broken local link in {file.name}: {target}"
            checked += 1
    migrations = list((ROOT / "supabase/migrations").glob("*context_comparison*.sql"))
    assert len(migrations) == 6 and all(
        "commit;" in f.read_text(encoding="utf-8").lower() for f in migrations
    )
    assert not any("epoch_invalidation" in f.name for f in migrations)
    print(
        json.dumps(
            dict(
                result="PASS_EVIDENCE_STRUCTURE_ONLY",
                cases=82,
                counts=dict(counts),
                local_links_checked=checked,
                migrations=len(migrations),
                planned_visualization_cases=len(visual_cases),
                visualization_status=extension["status"],
            )
        )
    )


if __name__ == "__main__":
    main()
