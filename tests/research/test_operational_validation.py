import hashlib
import json
import time

import pytest

from scripts.validation.resource_sampler import ResourceSampler
from scripts.validation.restore_integrity import verify_backup, write_manifest


def test_sampler_observes_allocation_and_stops_on_exception(tmp_path):
    (tmp_path / "memory.current").write_text("12345")
    (tmp_path / "memory.peak").write_text("23456")
    with pytest.raises(RuntimeError, match="authored failure"):
        with ResourceSampler(0.005, tmp_path) as sampler:
            allocation = bytearray(8 * 1024 * 1024)
            time.sleep(0.025)
            assert allocation[0] == 0
            raise RuntimeError("authored failure")
    assert not sampler.thread.is_alive()
    assert sampler.receipt["samples"] >= 2
    assert sampler.receipt["sampled_process_peak_rss_bytes"] > 0
    assert sampler.receipt["sampled_cgroup_peak_bytes"] == 12345
    assert sampler.receipt["kernel_cgroup_lifetime_peak_bytes"] == 23456


def test_absent_cgroup_is_not_invented(tmp_path):
    with ResourceSampler(cgroup=tmp_path) as sampler:
        pass
    assert sampler.receipt["kernel_cgroup_lifetime_peak_bytes"] is None
    assert sampler.receipt["sampled_cgroup_peak_bytes"] is None


@pytest.mark.parametrize("mutation", ["dump", "manifest", "missing", "anchor", "scope", "format"])
def test_backup_integrity_rejects_damage_and_self_promotion(tmp_path, mutation):
    report = tmp_path / "receipt.json"
    dump = report.with_suffix(".authored.dump")
    manifest = report.with_suffix(".manifest.json")
    content = b"PGDMPauthored fixture"
    dump.write_bytes(content)
    trust = write_manifest(report, content, {})
    assert verify_backup(dump, manifest, trust)[0] == content
    if mutation == "dump":
        dump.write_bytes(content + b"changed")
    elif mutation == "manifest":
        manifest.write_bytes(manifest.read_bytes() + b" ")
    elif mutation == "missing":
        dump.unlink()
    elif mutation == "anchor":
        trust = "0" * 64
    else:
        data = json.loads(manifest.read_bytes())
        data[mutation] = "managed_project" if mutation == "scope" else "unknown"
        manifest.write_text(json.dumps(data))
        trust = hashlib.sha256(manifest.read_bytes()).hexdigest()
    with pytest.raises((ValueError, OSError)):
        verify_backup(dump, manifest, trust)
