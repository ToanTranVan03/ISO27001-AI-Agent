import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './tests',
  use: { channel: 'msedge', viewport: { width: 1600, height: 960 } },
})
