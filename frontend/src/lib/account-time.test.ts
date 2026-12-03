import {expect, test} from "vitest";
import {accountInputToUtc, accountTimeInput, formatAccountTime, formatSourceAge} from "./account-time";

test.each([
  ["2026-01-02T00:30:00Z", "America/New_York", "2026-01-01T19:30"],
  ["2026-07-02T00:30:00Z", "America/New_York", "2026-07-01T20:30"],
  ["2026-01-01T12:00:00Z", "Asia/Kolkata", "2026-01-01T17:30"],
  ["2026-01-01T12:00:00Z", "Asia/Kathmandu", "2026-01-01T17:45"],
  ["2026-01-01T12:00:00Z", "UTC", "2026-01-01T12:00"],
])("local input preserves the instant across date/offset changes: %s %s", (utc, zone, local) => {
  expect(accountTimeInput(utc, zone)).toBe(local);
  expect(accountInputToUtc(local, zone)).toBe(new Date(utc).toISOString());
});

test.each([
  ["2026-03-08T02:30", "America/New_York", "does not exist"],
  ["2026-11-01T01:30", "America/New_York", "occurs twice"],
  ["2026-10-04T02:15", "Australia/Lord_Howe", "does not exist"],
  ["2026-04-05T01:45", "Australia/Lord_Howe", "occurs twice"],
])("DST gaps and folds are not guessed: %s %s", (local, zone, reason) => {
  expect(() => accountInputToUtc(local, zone)).toThrow(reason);
});

test.each(["", "2026-02-30T12:00", "2026-00-12T12:00", "2026-01-01T24:00", "2026-01-01T12:60", "2026-01-01T12:00:60"])("invalid local input is rejected: %s", value => {
  expect(() => accountInputToUtc(value, "America/New_York")).toThrow();
});

test("display follows the account zone and duration does not depend on a timezone", () => {
  expect(formatAccountTime("2026-01-01T12:00:00Z", "Asia/Kolkata")).toContain("(Asia/Kolkata)");
  expect(formatAccountTime("invalid", "Asia/Kolkata")).toBe("Time unavailable");
  expect(formatSourceAge(3137 * 60)).toBe("52h 17m");
  expect(formatSourceAge(0)).toBe("0m");
});
