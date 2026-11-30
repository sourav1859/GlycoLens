import { defineConfig } from "@playwright/test";
if(process.env.GLYCOLENS_LIVE_WORKSPACE_TEST!=="1")throw new Error("Live workspace tests require explicit opt-in and tagged cloud fixtures");
export default defineConfig({testDir:"./e2e-live",outputDir:"../.cache/ui-refresh/live-playwright",workers:1,retries:0,timeout:90000,use:{baseURL:process.env.GLYCOLENS_LIVE_BASE_URL??"http://127.0.0.1:3001",viewport:{width:1440,height:1000},trace:"off",screenshot:"off"}});
