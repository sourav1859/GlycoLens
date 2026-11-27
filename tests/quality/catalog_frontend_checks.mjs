// Dependency-free checks of the actual TypeScript helper. This is not Vitest.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
const code = readFileSync(new URL("../../frontend/src/lib/meal-facts.ts", import.meta.url), "utf8");
const { isFood, portionFacts } = await import("data:text/javascript;base64," + Buffer.from(stripTypeScriptTypes(code)).toString("base64"));
const food = { name: "Synthetic", source: "fixture", source_food_id: "fixture", nutrient_basis_g: 100, calories: 400, carbs_g: 80, protein_g: 10, fat_g: 4, fiber_g: 5 };
let passed = 0;
function check(fn) { fn(); passed++; }
check(() => assert.equal(isFood(food), true));
check(() => { const { nutrient_basis_g, ...missing } = food; assert.equal(isFood(missing), false); });
for (const value of [Infinity, -Infinity, NaN, 0, -1]) check(() => assert.equal(isFood({ ...food, nutrient_basis_g: value }), false));
check(() => assert.equal(portionFacts([{ food, grams: 200 }], 4, 1.5).calories, 300));
check(() => assert.equal(portionFacts([{ food: { ...food, fiber_g: null }, grams: 100 }], 1, 1).fiber_g, null));
check(() => assert.equal(portionFacts([{ food: { ...food, calories: 0 }, grams: 100 }], 1, 1).calories, 0));
check(() => assert.equal(portionFacts([{ food, grams: Infinity }], 1, 1), null));
check(() => assert.equal(portionFacts([{ food, grams: 100 }], 0, 1), null));
console.log(JSON.stringify({ actual_typescript_helper_checks: passed, failed: 0, runner: "Node 22 stripTypeScriptTypes; Vitest not executed" }));
