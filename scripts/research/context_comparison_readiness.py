"""Read metadata only; candidate identifiers never prove fresh evaluation people."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def inventory(path):
    path = path.resolve()
    if not path.is_relative_to(ROOT / "artifacts/evaluation-results"):
        raise ValueError("Use the ignored research metadata directory")
    raw = path.read_bytes()
    manifest = json.loads(raw)
    assignments = manifest["all_development_assignments"]
    selected = {(r["source"], str(r["sid"])) for r in manifest["development"]}
    reserved = {
        (r["source"], str(r["sid"]))
        for role in ("primary_test", "source_test")
        for r in manifest[role]
    }
    candidates = [r for r in assignments if not r["selected"]]
    keys = {(r["source"], str(r["sid"])) for r in candidates}
    if len(keys) != len(candidates) or keys & (selected | reserved):
        raise ValueError(
            "Candidate metadata overlaps a consumed/reserved source-qualified identity"
        )
    return dict(
        schema_version="comparison-data-readiness-1",
        manifest_sha256=hashlib.sha256(raw).hexdigest(),
        selected_development=len(selected),
        candidate_source_qualified_ids=len(keys),
        candidate_source_split_counts=dict(
            sorted(Counter(f"{r['source']}:{r['split']}" for r in candidates).items())
        ),
        source_qualified_overlap=0,
        qualification="BLOCKED_PENDING_AUDIT",
        blockers=[
            "Source-qualified IDs are not proven unique people across aliases/datasets.",
            "Rights and complete outcome-access history require review before a fresh holdout is frozen.",
            "MetaboNet feature schema does not supply the protein/fat/fibre channels required for paired C3.",
            "No new evaluation outcomes were opened and no candidate was reserved by this inventory.",
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(inventory(args.manifest), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
