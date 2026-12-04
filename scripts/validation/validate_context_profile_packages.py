"""Recheck completed private quarantine packages without any clinical data."""

import argparse
import json
from pathlib import Path

from research.models.staged_context_package import (
    FORMAT,
    _checked,
    _json,
    authored_request,
    load_staged_package,
)
from research.pipelines.run_uom_retrospective import ROOT, write


def verify(directory, completion_sha256):
    directory = directory.resolve(strict=True)
    complete = _json(_checked(directory, "complete.json", completion_sha256, 32768))
    expected = {f"fold-{f}-{c}" for f in range(3) for c in ("C0", "C1", "C2", "C3")}
    if (
        complete.get("format_version") != FORMAT
        or complete.get("usage") != "offline_validation_only"
        or complete.get("app_admitted") is not False
        or not isinstance(complete.get("packages"), dict)
        or set(complete["packages"]) != expected
    ):
        raise ValueError("complete quarantine index required")
    for key, anchor in complete["packages"].items():
        _, fold, context = key.split("-")
        model = load_staged_package(
            directory / key, anchor, context=context, fold=int(fold), offline_validation=True
        )
        for missing in (False, True):
            model.predict(authored_request(context, missing=missing))
        try:
            load_staged_package(
                directory / key, anchor, context=context, fold=int(fold), offline_validation=False
            )
        except ValueError:
            pass
        else:
            raise ValueError("quarantine admission guard failed")
    return dict(
        status="PASS_EXISTING_QUARANTINE_INTEGRITY",
        completion_sha256=completion_sha256,
        packages_verified=12,
        authored_requests=24,
        application_usage_rejections=12,
        app_admitted=False,
        clinical_rows_read=False,
        models_fitted=False,
        calibration_refitted=False,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--completion-sha256", required=True)
    args = parser.parse_args()
    result = verify(args.directory, args.completion_sha256)
    write(ROOT / "docs/testing/context-profile-package-recheck.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
