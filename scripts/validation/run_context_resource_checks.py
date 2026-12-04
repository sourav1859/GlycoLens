"""Run each authored model family in a fresh, network-disabled cached API image."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
COMPLETION = "de7f23be1b292c5bbbf2fb419b655bc9f47575d03884c3de51d9c6bcaf5ab432"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authored-offline", action="store_true", required=True)
    args = parser.parse_args()
    if not args.authored_offline:
        raise ValueError("explicit authored offline validation required")
    inspected = json.loads(
        subprocess.run(
            ["docker", "inspect", "glycolens-local-api-1"],
            capture_output=True,
            check=True,
        ).stdout
    )[0]
    # Never forward the app environment (provider secrets/URLs/Auth flags).
    selected = {}
    for item in inspected["Config"]["Env"]:
        key, _, value = item.partition("=")
        if key in {"GLYCOLENS_LIGHTGBM_BUNDLE_DIR", "GLYCOLENS_LIGHTGBM_MANIFEST_SHA256"}:
            selected[key] = value
    if set(selected) != {"GLYCOLENS_LIGHTGBM_BUNDLE_DIR", "GLYCOLENS_LIGHTGBM_MANIFEST_SHA256"}:
        raise ValueError("existing native trust configuration missing")
    receipts = {}
    for family in ("existing-seven", "quarantine-twelve"):
        name = "glycolens-resource-" + uuid4().hex[:12]
        command = [
            "docker",
            "run",
            "--rm",
            "--name",
            name,
            "--network",
            "none",
            "--memory",
            "2g",
            "--cpus",
            "2",
            "--pids-limit",
            "256",
            "--read-only",
            "--tmpfs",
            "/tmp:rw,size=134217728",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges:true",
            "--volumes-from",
            "glycolens-local-api-1:ro",
        ]
        for key, value in {
            **selected,
            "HF_HUB_OFFLINE": "1",
            "OMP_NUM_THREADS": "2",
            "MKL_NUM_THREADS": "2",
        }.items():
            command += ["--env", key + "=" + value]
        for source, target in (
            (ROOT / "scripts/validation", "/app/scripts/validation"),
            (ROOT / "research", "/app/research"),
        ):
            command += ["--mount", f"type=bind,source={source},target={target},readonly"]
        if family == "quarantine-twelve":
            command += [
                "--mount",
                f"type=bind,source={ROOT / 'artifacts/models/context-profile-staging/uom-v1'},target=/staged,readonly",
            ]
        command += [
            inspected["Image"],
            "/app/.venv/bin/python",
            "-m",
            "scripts.validation.profile_context_resources",
            "--family",
            family,
        ]
        if family == "quarantine-twelve":
            command += ["--packages", "/staged", "--completion-sha256", COMPLETION]
        try:
            run = subprocess.run(command, capture_output=True, timeout=180, check=False)
            if run.returncode:
                raise RuntimeError(
                    "Isolated resource probe failed: " + run.stderr.decode(errors="replace")[-1500:]
                )
            receipts[family] = json.loads(run.stdout.decode().splitlines()[-1])
        finally:
            # Only our generated container; --rm may already have removed it.
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, check=False)
    result = dict(
        status="PASS_AUTHORED_ISOLATED_RESOURCE_CHECKS",
        image_id=inspected["Image"],
        network="none",
        memory_limit_bytes=2 * 1024**3,
        cpu_limit=2,
        fresh_containers=2,
        families=receipts,
        app_configuration_changed=False,
        scope="Local authored engineering benchmark; quarantine family is offline only.",
    )
    result["tool_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (
            Path(__file__),
            ROOT / "scripts/validation/profile_context_resources.py",
            ROOT / "scripts/validation/resource_sampler.py",
        )
    }
    output = ROOT / "docs/testing/context-resource-validation.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            dict(
                status=result["status"],
                families={
                    k: dict(
                        predictions=v["predictions"],
                        peak_process=v["resources"]["sampled_process_peak_rss_bytes"],
                        kernel_peak=v["resources"]["kernel_cgroup_lifetime_peak_bytes"],
                    )
                    for k, v in receipts.items()
                },
            )
        )
    )


if __name__ == "__main__":
    main()
