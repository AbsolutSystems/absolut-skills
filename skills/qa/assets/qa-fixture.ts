// as:qa-fixture v1 — copied by as:qa-docs; do not edit (a newer version replaces it).
// Scenario scripts import `test` and `expect` from here. `checkpoint(id, check)` runs the assertions of one
// checkpoint as a step named by its ID, takes the full-page screenshot as:qa expects, and records the console
// errors and 5xx responses seen since the previous checkpoint. as:qa treats any of those as a replay that is not
// clean and executes the scenario in the browser instead.
import * as fs from 'node:fs';
import * as path from 'node:path';
import { test as base, expect } from '@playwright/test';

export { expect };

type Checkpoint = (id: string, check: () => Promise<void>) => Promise<void>;

export const test = base.extend<{ checkpoint: Checkpoint }>({
  checkpoint: async ({ page }, use, testInfo) => {
    const dir = process.env.AS_QA_RUN_DIR ?? path.join('.qa', 'replay');
    const first = testInfo.config.projects[0]?.name === testInfo.project.name;
    const suffix = first || !testInfo.project.name ? '' : `-${testInfo.project.name}`;
    const noise: string[] = [];
    page.on('console', (message) => {
      if (message.type() === 'error') noise.push(`console: ${message.text()}`);
    });
    page.on('pageerror', (error) => noise.push(`console: ${error.message}`));
    page.on('response', (response) => {
      if (response.status() >= 500) {
        noise.push(`request: ${response.request().method()} ${new URL(response.url()).pathname} ${response.status()}`);
      }
    });
    await use(async (id, check) => {
      await base.step(id, async () => {
        const file = path.join(dir, `${id.replace(/\//g, '-')}${suffix}.png`);
        try {
          await check();
        } finally {
          fs.mkdirSync(dir, { recursive: true });
          await page.screenshot({ path: file, fullPage: true }).catch(() => undefined);
          await testInfo.attach(`as-qa:${id}`, {
            body: JSON.stringify({ screenshot: file, noise: noise.splice(0) }),
            contentType: 'application/json',
          });
        }
      });
    });
  },
});
