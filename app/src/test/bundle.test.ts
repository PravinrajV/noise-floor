// @vitest-environment node
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { build } from 'vite'
import { aggregatesPlugin } from '../../build/aggregates-plugin'

const appRoot = path.resolve(import.meta.dirname, '../..')

function synthetic(marker: string) {
  const fixture = JSON.parse(
    fs.readFileSync(path.resolve(appRoot, '../data/fixtures/sample.synthetic.json'), 'utf-8'),
  )
  fixture.source.label = marker
  return JSON.stringify(fixture)
}

async function bundleText(dataRoot: string, file: string, outDir: string): Promise<string> {
  await build({
    root: appRoot,
    configFile: false,
    logLevel: 'silent',
    base: './',
    plugins: [aggregatesPlugin({ file, dataRoot })],
    build: {
      outDir,
      emptyOutDir: true,
      write: true,
      rollupOptions: { input: path.join(appRoot, 'src/test/bundle-entry.ts') },
    },
  })
  const files = fs.readdirSync(path.join(outDir, 'assets'), { recursive: true }) as string[]
  return files
    .filter((f) => f.endsWith('.js'))
    .map((f) => fs.readFileSync(path.join(outDir, 'assets', f), 'utf-8'))
    .join('\n')
}

describe('data bundling', () => {
  let tmp: string
  beforeAll(() => {
    tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'nf-bundle-'))
  })
  afterAll(() => fs.rmSync(tmp, { recursive: true, force: true }))

  it('bundles the configured file and no other file in the same data folder', async () => {
    const dataRoot = path.join(tmp, 'data')
    fs.mkdirSync(path.join(dataRoot, 'fixtures'), { recursive: true })
    fs.mkdirSync(path.join(dataRoot, 'aggregates'), { recursive: true })
    const configured = path.join(dataRoot, 'fixtures', 'configured.json')
    fs.writeFileSync(configured, synthetic('MARKER_CONFIGURED_FILE'))
    fs.writeFileSync(path.join(dataRoot, 'fixtures', 'sibling.json'), synthetic('MARKER_SIBLING_FILE'))
    fs.writeFileSync(path.join(dataRoot, 'aggregates', 'other.json'), synthetic('MARKER_OTHER_FILE'))

    const text = await bundleText(dataRoot, configured, path.join(tmp, 'dist-temp'))
    expect(text).toContain('MARKER_CONFIGURED_FILE')
    expect(text).not.toContain('MARKER_SIBLING_FILE')
    expect(text).not.toContain('MARKER_OTHER_FILE')
  }, 60_000)

  it('refuses a file outside the data folder', async () => {
    const outside = path.join(tmp, 'outside.json')
    fs.writeFileSync(outside, synthetic('MARKER_OUTSIDE'))
    await expect(bundleText(path.join(tmp, 'data'), outside, path.join(tmp, 'dist-outside'))).rejects.toThrow(
      /must name a \.json file under/,
    )
  }, 60_000)

  it('bundles only the configured file from the real data folder', async () => {
    const { AGGREGATES_PATH } = await import('../config')
    const dataRoot = path.resolve(appRoot, '../data')
    const configured = path.resolve(appRoot, 'src', AGGREGATES_PATH)
    const configuredLabel = JSON.parse(fs.readFileSync(configured, 'utf-8')).source.label as string

    const text = await bundleText(dataRoot, configured, path.join(tmp, 'dist-real'))
    expect(text).toContain(configuredLabel)
    for (const dir of fs.readdirSync(dataRoot)) {
      const full = path.join(dataRoot, dir)
      if (!fs.statSync(full).isDirectory()) continue
      for (const name of fs.readdirSync(full).filter((n) => n.endsWith('.json'))) {
        const other = path.join(full, name)
        if (other === configured) continue
        const label = JSON.parse(fs.readFileSync(other, 'utf-8')).source?.label
        if (typeof label === 'string' && label !== configuredLabel) expect(text).not.toContain(label)
      }
    }
  }, 60_000)
})
