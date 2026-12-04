"""Reproduce candidate qualification from pinned existing metadata/aggregates only."""

import argparse
import hashlib
import json
from pathlib import Path

from research.evaluation.data_qualification import assess_candidates, load_evidence

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config/context-data-qualification.json"


def qualify(output):
    protocol_bytes = CONFIG.read_bytes()
    protocol = json.loads(protocol_bytes)
    if (
        protocol["version"] != "context-data-qualification-1"
        or protocol["purpose"] != "metadata_and_retained_aggregate_access_audit_only"
    ):
        raise ValueError("unsupported metadata audit protocol")
    values, receipts = load_evidence(ROOT, protocol["evidence"])
    result = assess_candidates(**values)
    result.update(
        {"protocol_sha256": hashlib.sha256(protocol_bytes).hexdigest(), "evidence": receipts}
    )
    output = output.resolve()
    if not output.is_relative_to(ROOT / "artifacts/evaluation-results"):
        raise ValueError("new report must remain in ignored evaluation directory")
    output.mkdir(parents=True, exist_ok=False)
    (output / "qualification-summary.json").write_text(
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    (output / "qualification-protocol.json").write_bytes(protocol_bytes)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = qualify(args.output)
    print(
        json.dumps(
            {
                k: result[k]
                for k in (
                    "status",
                    "candidate_count",
                    "prior_numeric_aggregate_exposure_count",
                    "strict_unopened_confirmation_count",
                    "independent_evaluation_allowed",
                )
            }
        )
    )


if __name__ == "__main__":
    main()
