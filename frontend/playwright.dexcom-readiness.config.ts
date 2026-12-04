import { defineConfig } from "@playwright/test";

// Uses the installed app on 3001; Chrome remains explicitly deferred.
export default defineConfig({
  testDir: "./e2e", testMatch: ["dexcom-readiness.spec.ts", "dexcom-forecasting.spec.ts", "dexcom-sandbox.spec.ts"],
  outputDir: "../.cache/dexcom-readiness/playwright", workers: 1, retries: 0, timeout: 60000,
  use: { baseURL: "http://127.0.0.1:3001", trace: "off", screenshot: "off", timezoneId: "America/Los_Angeles" },
  projects: [
    { name: "windows-edge", use: { browserName: "chromium", channel: "msedge", viewport: { width: 1280, height: 900 } } },
    { name: "webkit-mobile-emulation", use: { browserName: "webkit", viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } },
  ],
});
