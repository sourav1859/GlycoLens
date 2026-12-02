"""Verify existing user-selected private key backup without exposing its contents."""
import argparse
import json
import os
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from backend.app.core.settings import load_local_configuration
from backend.app.services.integrations.dexcom.security import decrypt, encrypt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup", type=Path, required=True)
    args = parser.parse_args()
    load_local_configuration()
    backup = args.backup.resolve()
    root = Path(__file__).resolve().parents[2]
    assert not backup.is_relative_to(root), "Private backup must be outside the repository"
    restored = json.loads(backup.read_text(encoding="utf-8"))
    assert restored["active_key_id"] == os.environ["GLYCOLENS_DEXCOM_KEY_ID"]
    assert restored["keyring"] == json.loads(os.environ["GLYCOLENS_DEXCOM_KEYS"])
    owner, connection = str(uuid4()), str(uuid4())
    box = encrypt(owner, connection, {"oracle": "independently-authored-recovery-check"})
    with patch.dict(os.environ, GLYCOLENS_DEXCOM_KEYS=json.dumps(restored["keyring"]),
                    GLYCOLENS_DEXCOM_KEY_ID=restored["active_key_id"]):
        assert decrypt(owner, connection, box)["oracle"] == "independently-authored-recovery-check"
    result = dict(status="PASS_LOCAL_KEY_RECOVERY", backup_matches_active_keyring=True,
                  authored_ciphertext_restored=True, off_device=False, secret_values_returned=False)
    (root / ".cache/gl25-local-key-recovery.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
