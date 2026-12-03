import { defineConfig } from "@playwright/test";
// Uses the built local app, with Auth/API requests intercepted by authored fixtures.
// Never starts another server or touches the unrelated service on port 3000.
export default defineConfig({testDir:"./e2e",testMatch:["context-comparison.spec.ts","context-visualizations.spec.ts","context-acceptance.spec.ts","meal-forecast-selection.spec.ts"],outputDir:"../.cache/context-comparison/playwright",workers:1,retries:0,timeout:60000,use:{baseURL:"http://127.0.0.1:3001",trace:"off",screenshot:"off",timezoneId:"America/Los_Angeles"},projects:[{name:"desktop",use:{viewport:{width:1280,height:900}}},{name:"mobile",use:{viewport:{width:390,height:844},hasTouch:true}}]});
