import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/browser',
  // A committed test.only would silently cut CI to one test (re-review 2026-12-11).
  forbidOnly: !!process.env.CI,
  timeout: 30_000,
  expect: { timeout: 5_000 },
  reporter: 'list',
  webServer: {
    command: 'npm run build && python3 -m http.server 4173 --bind 127.0.0.1 --directory dist',
    url: 'http://127.0.0.1:4173/index.html',
    // Never reuse a server already on the port: it may be serving another
    // checkout's build, and the run would pass or fail on the wrong code.
    // If the port is taken the run stops with a clear error instead.
    reuseExistingServer: false,
    // The build validates every page record (list-checked), beside other suites on CI.
    timeout: 180_000,
  },
  use: {
    baseURL: 'http://127.0.0.1:4173',
    trace: 'on-first-retry',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
  ],
});
