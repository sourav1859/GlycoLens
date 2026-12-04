"""External-anchor verification for authored local restore bundles only."""

import hashlib
import json
from pathlib import Path
import re
import argparse

MAX_DUMP_BYTES = 32 * 1024 * 1024


def write_manifest(directory, dump, metadata):
    directory = Path(directory)
    value = dict(
        format="authored-comparison-backup-1",
        scope="authored_local_only",
        dump_sha256=hashlib.sha256(dump).hexdigest(),
        dump_bytes=len(dump),
        metadata=metadata,
    )
    content = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    directory.with_suffix(".manifest.json").write_bytes(content)
    return hashlib.sha256(content).hexdigest()


def verify_backup(dump_path, manifest_path, trusted_manifest_sha256):
    if not re.fullmatch("[a-f0-9]{64}", trusted_manifest_sha256 or ""):
        raise ValueError("external manifest digest required")
    dump_path, manifest_path = Path(dump_path), Path(manifest_path)
    if manifest_path.stat().st_size > 32768 or dump_path.stat().st_size > MAX_DUMP_BYTES:
        raise ValueError("authored backup exceeds size limit")
    content = manifest_path.read_bytes()
    if hashlib.sha256(content).hexdigest() != trusted_manifest_sha256:
        raise ValueError("manifest trust mismatch")
    manifest = json.loads(content)
    if (
        set(manifest) != {"format", "scope", "dump_sha256", "dump_bytes", "metadata"}
        or manifest["format"] != "authored-comparison-backup-1"
        or manifest["scope"] != "authored_local_only"
    ):
        raise ValueError("authored backup manifest required")
    dump = dump_path.read_bytes()
    if (
        not dump.startswith(b"PGDMP")
        or len(dump) != manifest["dump_bytes"]
        or hashlib.sha256(dump).hexdigest() != manifest["dump_sha256"]
    ):
        raise ValueError("backup bytes differ")
    return dump, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dump", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    dump, _ = verify_backup(args.dump, args.manifest, args.manifest_sha256)
    print(
        json.dumps(
            dict(
                status="PASS_AUTHORED_BACKUP_INTEGRITY_ONLY",
                bytes=len(dump),
                database_restored=False,
                off_device_recovery=False,
            )
        )
    )


if __name__ == "__main__":
    main()
