// as:qa-config v1 — written by as:qa-docs from its template. Scenario scripts of as:qa run with this file only.
// Projects are the viewports of rule R1 in docs/qa/index.md, the first one first; keep their names in sync with it.
// A script runs only on the viewports its tags name (@desktop, @mobile): each project greps for its own tag.
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: '.',
  testMatch: '*.spec.ts',
  // One retry tells a script that fails from one that only fails sometimes; as:qa reports the second as flaky.
  retries: 1,
  // Scenarios share the test data, as they share one browser when an agent executes them.
  workers: 1,
  outputDir: '../../.qa/playwright',
  use: {
    baseURL: process.env.AS_QA_URL ?? 'http://localhost:5173',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'desktop', grep: /@desktop\b/, use: { viewport: { width: 1440, height: 900 } } },
    { name: 'mobile', grep: /@mobile\b/, use: { viewport: { width: 390, height: 844 } } },
  ],
});
