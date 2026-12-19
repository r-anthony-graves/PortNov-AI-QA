const fs = require('fs');
const path = require('path');
const { defineConfig } = require('@playwright/test');

// Load .env (settings) and plates.env (PLATES from the last run) if they exist.
// Variables already set in the shell or CI take priority.
for (const name of ['.env', 'plates.env']) {
  const envFile = path.join(__dirname, name);
  if (fs.existsSync(envFile)) process.loadEnvFile(envFile);
}

module.exports = defineConfig({
  testDir: './tests',
  timeout: 60_000,
  workers: 2,
  reporter: [['list'], ['html', { open: 'never' }], ['./lib/platesReporter.js']],
  use: {
    baseURL: process.env.PLATE_BASE_URL || 'https://image-ai.portnov.com',
    // Traces record request headers, which include the API key.
    trace: 'off',
  },
});
