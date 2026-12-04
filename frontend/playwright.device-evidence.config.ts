import { defineConfig } from "@playwright/test";

// Actual installed desktop channels + named engine emulation, never physical-phone evidence.
export default defineConfig({
  testDir: "./e2e",
  testMatch: ["context-comparison.spec.ts", "context-visualizations.spec.ts", "retrospective-research.spec.ts"],
  outputDir: "../.cache/device-evidence/playwright",
  reporter: [["line"], ["json", { outputFile: "../.cache/device-evidence/results.json" }]],
  workers: 1, retries: 0, timeout: 60000,
  use: { baseURL: "http://127.0.0.1:3001", trace: "off", screenshot: "off", timezoneId: "America/Los_Angeles" },
  projects: [
    { name: "windows-chrome", use: { browserName: "chromium", channel: "chrome", viewport: { width: 1280, height: 900 } } },
    { name: "windows-edge", use: { browserName: "chromium", channel: "msedge", viewport: { width: 1280, height: 900 } } },
    { name: "firefox-engine", use: { browserName: "firefox", viewport: { width: 1280, height: 900 } } },
    { name: "webkit-mobile-emulation", use: { browserName: "webkit", viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } },
  ],
});
