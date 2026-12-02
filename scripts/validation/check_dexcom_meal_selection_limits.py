"""Authored complete-day/slot boundaries using one disposable managed-dev owner."""
from datetime import datetime, timedelta, timezone
import json
from uuid import uuid4

from scripts.testing.forecast_selection_cloud import SelectionHarness
from scripts.dev.cloud_preflight import ROOT, new_run_id, read_configuration


def main():
    harness = SelectionHarness(read_configuration(), allow_cloud=True, run_id=new_run_id())
    report = dict(status="RUNNING", provider_calls=0, model_calls=0, credentials_persisted=False)
    try:
        with harness.bounded_network():
            owner = harness.create_user("df25_selection_limits")
            harness.api(owner, "POST", "me/bootstrap", {})
            start = datetime(2026,11,30,12,tzinfo=timezone.utc)
            meals = [dict(id=str(uuid4()), user_id=owner["id"], workspace="personal",
                          name="Authored selection limit dinner", state="logged", revision=1,
                          meal_type="snack" if i>=49 else "dinner",
                          recorded_at=(start+timedelta(minutes=i)).isoformat(),
                          consumed_at=(start+timedelta(minutes=i)).isoformat(),carbs_g=15.4)
                     for i in range(51)]
            assert harness.request("POST","/rest/v1/meals",admin=True,body=meals).status_code == 201
            page = harness.api(owner,"GET","meals?workspace=personal&day=2026-11-30&limit=1")
            assert len(page["meals"]) == 1 and page["has_more"]
            denied = harness.api(owner,"POST","forecast-selections/resolve",
                                 dict(workspace="personal",day="2026-11-30"),expected=422)
            assert "LIMIT_EXCEEDED" in denied["detail"]
            # Change only the exact authored row; no original user is read or modified.
            assert harness.request("PATCH", f"/rest/v1/meals?id=eq.{meals[0]['id']}&user_id=eq.{owner['id']}",
                                   admin=True,body=dict(state="cancelled",consumed_at=None,revision=2)).status_code == 200
            resolved = harness.api(owner,"POST","forecast-selections/resolve",
                                   dict(workspace="personal",day="2026-11-30"))
            assert {m["id"] for m in resolved["meals"]} == {m["id"] for m in meals[1:]}
            dinner = harness.api(owner,"POST","forecast-selections/resolve",
                                 dict(workspace="personal",day="2026-11-30",slot="dinner"))
            assert {m["id"] for m in dinner["meals"]} == {m["id"] for m in meals[1:49]}
            report.update(status="PASS_COMPLETE_SELECTION_BOUNDARIES", visible_page=1,
                          whole_day_eligible=50, complete_dinner_slot=48,
                          fifty_one_rejected_without_truncation=True,cancelled_excluded=True)
    except Exception as exc:
        report.update(status="FAIL", error_type=type(exc).__name__)
        raise
    finally:
        with harness.bounded_network():
            harness.cleanup()
        report["cleanup_completed"] = harness.manifest["cleanup_completed"]
        (ROOT/".cache/gl25-selection-boundaries.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(report))


if __name__ == "__main__":
    main()
