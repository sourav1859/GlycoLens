"""Compile all discovery identities and independently admitted serving entries."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from uuid import UUID, uuid5

from backend.app.services.catalog.contracts import (
    canonical_gtin,
    fingerprint,
    valid_gtin,
    entries_digest,
)
from backend.app.services.catalog.discovery import POLICY, reason_bits
from scripts.catalog.import_release import prepared_release
from scripts.catalog.package import read_dataset, verify_package
from scripts.catalog.select_release import select


def compile_discovery(root):
    diagnostics = {}
    review, report = select(root, confirmed=True, expanded=True, diagnostics=diagnostics)
    # Keep the already admitted 5,546 payloads identical; new entries carry meal facts
    # while display instructions remain lossless in the immutable source archive.
    existing = json.loads((root / "approved-review-final.json").read_text(encoding="utf-8"))
    anchors = {(r["kind"], r["source_id"]): r for r in existing["reviews"]}
    review["reviews"] = [anchors.get((r["kind"], r["source_id"]), r) for r in review["reviews"]]
    canonical, begin = prepared_release(root, review)
    manifest = verify_package(root)
    categories = defaultdict(list)
    for row in read_dataset(root, "product_category_mapping"):
        categories[row["product_id"]].append(row["category_id"])
    rows = []
    gtins = Counter(
        canonical_gtin(r["gtin"]) for r in read_dataset(root, "products") if valid_gtin(r["gtin"])
    )
    for kind, dataset in (
        ("recipe", "recipes"),
        ("product", "products"),
        ("ingredient", "ingredients"),
    ):
        for source in read_dataset(root, dataset):
            name = source.get("title") or source.get("name")
            if not isinstance(name, str) or not 1 <= len(name.strip()) <= 500:
                raise ValueError("Discovery requires a bounded source name")
            aliases = source.get("common_names") or []
            if not isinstance(aliases, list):
                aliases = [aliases]
            keywords = " ".join(str(v) for v in [source.get("brand") or "", *aliases])
            if len(keywords) > 8000:
                raise ValueError("Discovery keywords exceed supported size")
            code = (
                canonical_gtin(source["gtin"])
                if kind == "product" and valid_gtin(source.get("gtin"))
                else None
            )
            if code and gtins[code] != 1:
                code = None
            flags = diagnostics[(kind, source["id"])]
            if kind == "product" and code is None:
                flags = sorted(set(flags) | {"INVALID_GTIN"})
            row = {
                "kind": kind,
                "source_id": source["id"],
                "name": name,
                "keywords": keywords,
                "cuisine_id": source.get("cuisine_id"),
                "category_ids": sorted(categories[source["id"]]),
                "flags": reason_bits(flags),
                "gtin": code,
            }
            row["fingerprint"] = fingerprint(row)
            rows.append(row)
    digest = entries_digest(rows)
    index_id = str(uuid5(UUID(manifest["release_id"]), POLICY + digest))
    rid = str(uuid5(UUID(index_id), begin["p_release"]))
    return (
        canonical,
        rows,
        review,
        {
            "format": "glycolens-discovery-v1",
            "policy": POLICY,
            "source_snapshot": manifest["release_id"],
            "package_fingerprint": review["package_fingerprint"],
            "serving": begin,
            "index_id": index_id,
            "discovery_release": rid,
            "digest": digest,
            "counts": dict(Counter(r["kind"] for r in rows)),
            "selection": report,
            "canonical_json_bytes": sum(
                len(json.dumps(e, ensure_ascii=False).encode()) for e in canonical
            ),
        },
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("package", type=Path)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if not a.output.resolve().is_relative_to(Path(".cache").resolve()):
        raise ValueError("Keep catalog artifacts private under .cache")
    a.output.mkdir(parents=True, exist_ok=True)
    canonical, rows, review, receipt = compile_discovery(a.package)
    for name, values in (("canonical", canonical), ("discovery", rows)):
        with gzip.open(a.output / (name + ".jsonl.gz"), "wt", encoding="utf-8", newline="\n") as f:
            for row in values:
                f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    for name, value in (("review.json", review), ("compiled.json", receipt)):
        (a.output / name).write_text(json.dumps(value, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "counts": receipt["counts"],
                "admitted": receipt["serving"]["p_counts"],
                "release": receipt["serving"]["p_release"],
                "canonical_json_bytes": receipt["canonical_json_bytes"],
            }
        )
    )


if __name__ == "__main__":
    main()
