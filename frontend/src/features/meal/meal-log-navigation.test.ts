import { expect, test } from "vitest";
import { mealLogReturnPath } from "./meal-log-navigation";

test("keeps the personal calendar date, view and page",()=>{
 expect(mealLogReturnPath("/meals?day=2026-12-06&view=weekly&offset=20&include_cancelled=true","personal")).toBe("/meals?day=2026-12-06&view=weekly&offset=20&include_cancelled=true");
});
test("keeps simulation filters without changing workspace",()=>{
 expect(mealLogReturnPath("/demo/meals?day=2026-01-02&slot=lunch&offset=20","simulation")).toBe("/demo/meals?day=2026-01-02&slot=lunch&offset=20");
});
test.each(["https://evil.invalid/meals","//evil.invalid/meals","/demo/meals","/meals/one","/meals/../settings","/\\evil.invalid/meals"])("rejects an unsafe personal return destination %s",value=>{
 expect(mealLogReturnPath(value,"personal")).toBeNull();
});
test("drops invalid filters and unrelated parameters",()=>{
 expect(mealLogReturnPath("/meals?day=2026-02-31&view=other&offset=-20&next=https://evil.invalid","personal")).toBe("/meals");
});
