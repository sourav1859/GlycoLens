"""Validate only allowlisted provider filesystem/WAL aggregates."""

import math
import re

NAMES = {
    "node_filesystem_size_bytes",
    "node_filesystem_avail_bytes",
    "node_filesystem_free_bytes",
    "node_filesystem_readonly",
    "node_filesystem_device_error",
    "pg_wal_size_mb",
}


def assess_metrics(text, *, data_mount="/data"):
    """Reject ambiguous/incomplete measurements; never infer disk from DB quota."""
    if len(text) > 4 * 1024 * 1024:
        raise ValueError("metrics response exceeds bound")
    observed = {}
    issues = []
    for line in text.splitlines():
        match = re.fullmatch(r"([a-zA-Z_:][a-zA-Z0-9_:]*)(\{[^\n]*\})?\s+(\S+)(?:\s+\S+)?", line)
        if not match or match[1] not in NAMES:
            continue
        name, labels = match[1], match[2] or ""
        if name != "pg_wal_size_mb":
            mount = re.search(r'(?:\{|,)mountpoint="([^"\\]*)"(?:,|\})', labels)
            if not mount or mount[1] != data_mount:
                continue
        if name in observed:
            issues.append("AMBIGUOUS_METRIC")
            continue
        try:
            value = float(match[3])
            if not math.isfinite(value) or value < 0:
                raise ValueError()
            observed[name] = value
        except ValueError:
            issues.append("INVALID_METRIC_VALUE")
    required = NAMES - {"pg_wal_size_mb"}
    if not required <= observed.keys():
        issues.append("DATA_FILESYSTEM_METRICS_INCOMPLETE")
    else:
        if not (
            observed["node_filesystem_avail_bytes"]
            <= observed["node_filesystem_free_bytes"]
            <= observed["node_filesystem_size_bytes"]
        ):
            issues.append("FILESYSTEM_SIZE_ORDER_INVALID")
        if observed["node_filesystem_readonly"] != 0:
            issues.append("DATA_FILESYSTEM_READ_ONLY")
        if observed["node_filesystem_device_error"] != 0:
            issues.append("DATA_FILESYSTEM_DEVICE_ERROR")
    return dict(
        mountpoint=data_mount,
        metrics=observed,
        reasons=sorted(set(issues)),
        physical_snapshot_verified=not issues,
        future_capacity_guaranteed=False,
        provider_quota_inferred=False,
    )


def application_headroom(*, retained, pending, reserve=100000000, limit=400000000):
    values = (retained, pending, reserve, limit)
    if any(type(v) is not int or v < 0 for v in values) or limit == 0:
        raise ValueError("nonnegative integer byte counts required")
    return dict(
        counted_relation_bytes=retained,
        pending_bytes=pending,
        reserve_bytes=reserve,
        limit_bytes=limit,
        additional_bytes=limit - retained - pending - reserve,
        admission_possible=retained + pending + reserve <= limit,
    )
