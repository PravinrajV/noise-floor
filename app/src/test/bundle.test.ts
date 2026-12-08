// @vitest-environment node
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { build } from 'vite'
import react from '@vitejs/plugin-react'
import { resolveAggregatesPath } from '../../vite.config'

const appRoot = path.resolve(import.meta.dirname, '../..')

function synthetic(matchLabel: string, sourceLabel: string) {
  const fixture = JSON.parse(
    fs.readFileSync(path.resolve(appRoot, '../data/fixtures/sample.synthetic.json'), 'utf-8'),
  )
  fixture.example.matchLabel = matchLabel
  fixture.source.label = sourceLabel
  return JSON.stringify(fixture)
}

async function buildWithAggregates(aggregatesFile: string, outDir: string): Promise<string> {
  await build({
    root: appRoot,
    configFile: false,
    logLevel: 'silent',
    base: './',
    plugins: [react()],
    resolve: {
      alias: {
        '@aggregates': aggregatesFile,
      },
    },
    build: {
      outDir,
      emptyOutDir: true,
      write: true,
    },
  })
  const assetsDir = path.join(outDir, 'assets')
  const files = fs.readdirSync(assetsDir)
  return files
    .filter((f) => f.endsWith('.js'))
    .map((f) => fs.readFileSync(path.join(assetsDir, f), 'utf-8'))
    .join('\n')
}

describe('data bundling', () => {
  let tmp: string
  beforeAll(() => {
    tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'nf-bundle-'))
  })
  afterAll(() => fs.rmSync(tmp, { recursive: true, force: true }))

  it('bundles only the configured file and excludes sibling files', async () => {
    const dataRoot = path.join(tmp, 'data')
    fs.mkdirSync(path.join(dataRoot, 'fixtures'), { recursive: true })
    fs.mkdirSync(path.join(dataRoot, 'aggregates'), { recursive: true })
    const configured = path.join(dataRoot, 'fixtures', 'configured.json')
    fs.writeFileSync(configured, synthetic('Match Configured', 'MARKER_CONFIGURED_FILE'))
    fs.writeFileSync(path.join(dataRoot, 'fixtures', 'sibling.json'), synthetic('Match Sibling', 'MARKER_SIBLING_FILE'))
    fs.writeFileSync(path.join(dataRoot, 'aggregates', 'other.json'), synthetic('Match Other', 'MARKER_OTHER_FILE'))

    const text = await buildWithAggregates(configured, path.join(tmp, 'dist-temp'))
    expect(text).toContain('MARKER_CONFIGURED_FILE')
    expect(text).toContain('Match Configured')
    expect(text).not.toContain('MARKER_SIBLING_FILE')
    expect(text).not.toContain('MARKER_OTHER_FILE')
    expect(text).not.toContain('Match Sibling')
    expect(text).not.toContain('Match Other')
  }, 60_000)

  it('fails with a clear error if NF_AGGREGATES points to a missing file', () => {
    const missing = path.join(tmp, 'does-not-exist.json')
    expect(() => resolveAggregatesPath(missing)).toThrow(/Aggregates file not found/)
  })
})
