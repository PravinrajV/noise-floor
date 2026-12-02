/// <reference types="vitest/config" />
import path from 'node:path'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { aggregatesPlugin } from './build/aggregates-plugin.ts'
import { AGGREGATES_PATH } from './src/config.ts'

const repoRoot = path.resolve(import.meta.dirname, '..')

export default defineConfig({
  plugins: [
    react(),
    aggregatesPlugin({
      file: path.resolve(import.meta.dirname, 'src', AGGREGATES_PATH),
      dataRoot: path.join(repoRoot, 'data'),
    }),
  ],
  base: './',
  server: { fs: { allow: [repoRoot] } },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    css: false,
  },
})
