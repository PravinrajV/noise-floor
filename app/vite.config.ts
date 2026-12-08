/// <reference types="vitest/config" />
import fs from 'node:fs'
import path from 'node:path'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const repoRoot = path.resolve(import.meta.dirname, '..')
const DEFAULT_AGGREGATES = 'data/fixtures/sample.synthetic.json'

export function resolveAggregatesPath(envValue: string | undefined = process.env.NF_AGGREGATES): string {
  const configured = envValue?.trim() || DEFAULT_AGGREGATES
  const resolved = path.isAbsolute(configured) ? configured : path.resolve(repoRoot, configured)
  if (!fs.existsSync(resolved)) {
    throw new Error(
      `Aggregates file not found: ${resolved} (from NF_AGGREGATES=${envValue ?? '<unset>'}).`,
    )
  }
  return resolved
}

const aggregatesFile = resolveAggregatesPath()

export default defineConfig({
  plugins: [react()],
  base: './',
  resolve: {
    alias: {
      '@aggregates': aggregatesFile,
    },
  },
  server: {
    fs: {
      allow: [repoRoot, path.dirname(aggregatesFile)],
    },
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    css: false,
  },
})
