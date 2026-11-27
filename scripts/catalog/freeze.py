"""Freeze exact canonical payloads and compiler hashes beside the private snapshot."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

from backend.app.services.catalog.contracts import CatalogError, canonical_json, fingerprint
from scripts.catalog.import_release import prepared_release


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("review", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    if not args.package.resolve().is_relative_to((root / ".cache").resolve()):
        raise CatalogError("Private package required")
    review = json.loads(args.review.read_text(encoding="utf-8"))
    entries, receipt = prepared_release(args.package, review)
    path = args.package / "canonical-entries.jsonl.gz"
    with path.open("xb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as stream:
            for entry in sorted(entries, key=lambda e: (e["kind"], e["source_id"])):
                stream.write((canonical_json(entry) + "\n").encode("utf-8"))
    sources = (
        "backend/app/services/catalog/contracts.py",
        "scripts/catalog/select_release.py",
        "scripts/catalog/validate.py",
        "scripts/catalog/import_release.py",
    )
    manifest = {
        "format": "glycolens-serving-canonical-v1",
        "receipt": receipt,
        "review_fingerprint": fingerprint(review),
        "rows": len(entries),
        "counts": dict(Counter(e["kind"] for e in entries)),
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "compressed_bytes": path.stat().st_size,
        "compiler_sha256": {
            p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in sources
        },
    }
    with (args.package / "canonical-manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2)
    print(
        json.dumps(
            {
                "canonical_payloads_frozen": len(entries),
                "compressed_bytes": path.stat().st_size,
                "release_id": receipt["p_release"],
            }
        )
    )


if __name__ == "__main__":
    main()
