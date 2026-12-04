import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { api } from "../../lib/application-api";
import { DexcomContextReadiness } from "./DexcomContextReadiness";
import { formatAccountTime } from "../../lib/account-time";

vi.mock("../../lib/application-api", () => ({ api: vi.fn() }));
const mocked = vi.mocked(api);
export function authoredReadiness() {
  return {
    schema_version: "dexcom_context_readiness_2", assessment_only: true, executable: false,
    retrospective: true, timing_policy: "dexcom_source_origin_capture_cutoff_v1",
    connection_state: "active", origin: "2026-12-04T14:00:00Z", captured_at: "2026-12-04T15:00:00Z", source_age_seconds: 3600,
    histories: { chronos: { usable_samples: 24, required_samples: 24, ready: true, reasons: [] },
      native_lightgbm: { usable_samples: 252, required_samples: 288, ready: false, reasons: ["REGULAR_HISTORY_INCOMPLETE"] } },
    events: { insulin_2h: 0, insulin_6h: 1, carbs_2h: 0, carbs_6h: 0, fast_acting_6h: 1, long_acting_6h: 0 },
    excluded: { foreign_scope: 0, invalid_record: 0, not_available_at_capture: 0, identity_conflict: 0, after_source_origin: 1 },
    coverage_labels: ["user_entered_incomplete"], insulin_coverage_verified: false, basal_delivery_stream_verified: false,
    source_meal_link_verified: false, native_lightgbm_transfer_reviewed: false, frozen_lightgbm_C3_supported: false,
    contexts: [
      { level: "C1", executable: false, reasons: ["INSULIN_COVERAGE_UNVERIFIED", "SOURCE_SPECIFIC_MODEL_ADAPTER_NOT_ADMITTED"] },
      { level: "C2", executable: false, reasons: ["SOURCE_MATCHED_MEAL_CONTEXT_UNVERIFIED", "NO_IMPORTED_CARBOHYDRATE_EVENTS"] },
      { level: "C3", executable: false, reasons: ["SOURCE_MATCHED_FULL_NUTRITION_UNAVAILABLE", "FROZEN_LIGHTGBM_C3_UNSUPPORTED"] },
    ],
  };
}

beforeEach(() => { mocked.mockReset(); mocked.mockResolvedValue(authoredReadiness()); });

test("shows blocked levels and actionable source evidence in account time without inference", async () => {
  render(<DexcomContextReadiness zone="America/New_York" scopeKey="source-a" />);
  expect(await screen.findByText("C1 · Recorded insulin · unavailable")).toBeVisible();
  fireEvent.click(screen.getByText("Review C1–C3 source requirements"));
  expect(screen.getByText(/252\/288 aligned readings/)).toBeVisible();
  expect(screen.getByText(/Source origin:/)).toHaveTextContent(formatAccountTime("2026-12-04T14:00:00Z", "America/New_York"));
  expect(screen.getByText(/0 insulin events in the last 2 hours; 1 in the last 6 hours/)).toBeVisible();
  expect(screen.getByText(/does not prove complete delivery/)).toBeVisible();
  expect(screen.getByText(/Personal saved meals are not verified/)).toBeVisible();
  expect(screen.getByText(/existing LightGBM weights do not support C3/)).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Refresh C1–C3 assessment" }));
  await waitFor(() => expect(mocked).toHaveBeenCalledTimes(2));
  expect(mocked.mock.calls.every(([path, options]) => path.endsWith("/context-readiness") && !options)).toBe(true);
  expect(screen.queryByRole("button", { name: /run/i })).not.toBeInTheDocument();
});

test("rejects execution-enabled responses and supports a clean retry", async () => {
  mocked.mockResolvedValueOnce({ ...authoredReadiness(), executable: true });
  render(<DexcomContextReadiness zone="UTC" scopeKey="a" />);
  expect(await screen.findByRole("alert")).toHaveTextContent("could not be checked");
  expect(screen.queryByText(/aligned readings/)).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Refresh C1–C3 assessment" }));
  expect(await screen.findByText("C1 · Recorded insulin · unavailable")).toBeVisible();
});

test("changing owner/source discards old results and in-flight responses", async () => {
  let finish!: (value: unknown) => void;
  mocked.mockImplementationOnce(() => new Promise(resolve => { finish = resolve; }));
  const { rerender } = render(<DexcomContextReadiness zone="UTC" scopeKey="old-owner-source" />);
  rerender(<DexcomContextReadiness zone="UTC" scopeKey="new-owner-source" />);
  expect(await screen.findByText("C1 · Recorded insulin · unavailable")).toBeVisible();
  finish({ ...authoredReadiness(), events: { ...authoredReadiness().events, insulin_6h: 999 } });
  await waitFor(() => expect(mocked).toHaveBeenCalledTimes(2));
  expect(screen.queryByText(/999 insulin/)).not.toBeInTheDocument();
});

test("a failed refresh clears previous counts rather than displaying stale assessment", async () => {
  const { container } = render(<DexcomContextReadiness zone="UTC" scopeKey="a" />);
  await screen.findByText("C1 · Recorded insulin · unavailable");
  mocked.mockRejectedValueOnce(new Error("SOURCE_CHANGED_RECHECK_READINESS"));
  fireEvent.click(screen.getByRole("button", { name: "Refresh C1–C3 assessment" }));
  expect(await screen.findByRole("alert")).toBeVisible();
  expect(container).not.toHaveTextContent("252/288");
});
