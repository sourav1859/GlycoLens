"""Metadata/presence-only local inventory; never copies or outputs secret values."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path

from backend.app.core.settings import load_local_configuration

ROOT = Path(__file__).resolve().parents[2]
GROUPS = {
    "database_api_access": ("SUPABASE_URL", "SUPABASE_SECRET_KEY", "SUPABASE_SERVICE_ROLE_KEY"),
    "dexcom": (
        "DEXCOM_CLIENT_ID",
        "DEXCOM_CLIENT_SECRET",
        "DEXCOM_REDIRECT_URI",
        "GLYCOLENS_DEXCOM_KEYS",
        "GLYCOLENS_DEXCOM_KEY_ID",
    ),
    "recipe_provider": ("LLM_API_KEY", "LLM_MODEL", "USDA_FDC_API_KEY"),
    "management_or_dump_access": ("SUPABASE_ACCESS_TOKEN", "SUPABASE_DB_URL", "DATABASE_URL"),
}


def directory_metadata(path):
    path = Path(path)
    if not path.exists():
        return dict(present=False, files=0, bytes=0)
    if path.is_symlink() or path.is_junction():
        raise ValueError("redirected inventory root")
    files, size = 0, 0

    def fail(error):
        raise error

    # No contents or patient/source filenames are inspected or returned.
    for current, dirs, names in os.walk(path, followlinks=False, onerror=fail):
        base = Path(current)
        dirs[:] = [d for d in dirs if not (base / d).is_symlink() and not (base / d).is_junction()]
        for name in names:
            item = base / name
            if item.is_symlink():
                continue
            files += 1
            size += item.stat().st_size
    return dict(present=True, files=files, bytes=size)


def main():
    load_local_configuration()
    result = dict(
        captured_at=datetime.now(timezone.utc).isoformat(),
        scope="presence and filesystem metadata only; no backup created",
        configuration_presence={
            group: {name: bool(os.environ.get(name)) for name in names}
            for group, names in GROUPS.items()
        },
        artifacts={
            name: directory_metadata(ROOT / path)
            for name, path in (
                ("simulation_and_owned_sources", "artifacts/simulation/app"),
                ("native_serving_bundle", "artifacts/models/lightgbm"),
                ("cached_chronos", "artifacts/models/huggingface"),
                ("quarantine_research_models", "artifacts/models/context-profile-staging"),
            )
        },
        env_file_present=(ROOT / ".env").is_file(),
        secret_values_returned=False,
        file_contents_returned=False,
        provider_calls=0,
        database_writes=0,
        recovery_complete=False,
        limitation="Local configuration presence is not a secure settings export. Reviewed locations do not prove no other backup exists.",
    )
    output = ROOT / ".cache/recovery-local-inventory.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
