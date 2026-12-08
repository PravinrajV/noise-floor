import fs from 'node:fs'
import path from 'node:path'

const appRoot = path.resolve(import.meta.dirname, '..')
const repoRoot = path.resolve(appRoot, '..')
const distAssetsDir = path.join(appRoot, 'dist', 'assets')
const defaultFixturePath = path.join(repoRoot, 'data', 'fixtures', 'sample.synthetic.json')

const envPath = process.env.NF_AGGREGATES?.trim()
const isDefaultBuild = !envPath
const configuredPath = envPath
  ? path.isAbsolute(envPath)
    ? envPath
    : path.resolve(repoRoot, envPath)
  : defaultFixturePath

if (!fs.existsSync(distAssetsDir)) {
  console.error(`check-dist: missing build output at ${distAssetsDir}`)
  process.exit(1)
}

const jsFiles = fs
  .readdirSync(distAssetsDir)
  .filter((name) => name.endsWith('.js'))
  .map((name) => ({ name, content: fs.readFileSync(path.join(distAssetsDir, name), 'utf-8') }))

// Match bundled aggregates objects by their schemaVersion + kind properties.
const aggregatesObjectRe =
  /schemaVersion\s*:\s*["'`]1["'`]\s*,\s*kind\s*:\s*["'`]noise-floor-aggregates["'`]/g
const matchLabelRe = /matchLabel\s*:\s*(["'`])((?:\\.|(?!\1).)*)\1/g

let aggregatesCount = 0
const foundMatchLabels = new Set()

for (const file of jsFiles) {
  const aggMatches = file.content.match(aggregatesObjectRe)
  if (aggMatches) aggregatesCount += aggMatches.length
  for (const m of file.content.matchAll(matchLabelRe)) {
    foundMatchLabels.add(m[2])
  }
}

if (aggregatesCount !== 1) {
  console.error(
    `check-dist: expected exactly 1 bundled aggregates object in dist/assets, found ${aggregatesCount}.`,
  )
  process.exit(1)
}

const expectedData = JSON.parse(fs.readFileSync(configuredPath, 'utf-8'))
const expectedMatchLabel = expectedData?.example?.matchLabel

if (typeof expectedMatchLabel !== 'string' || !expectedMatchLabel) {
  console.error(`check-dist: could not read example.matchLabel from ${configuredPath}`)
  process.exit(1)
}

if (isDefaultBuild) {
  const fixtureData = JSON.parse(fs.readFileSync(defaultFixturePath, 'utf-8'))
  const fixtureMatchLabel = fixtureData.example.matchLabel
  if (foundMatchLabels.size !== 1 || !foundMatchLabels.has(fixtureMatchLabel)) {
    console.error(
      `check-dist: default build must contain only fixture matchLabel "${fixtureMatchLabel}", found: ${[...foundMatchLabels].join(', ')}`,
    )
    process.exit(1)
  }
} else if (foundMatchLabels.size !== 1 || !foundMatchLabels.has(expectedMatchLabel)) {
  console.error(
    `check-dist: expected only matchLabel "${expectedMatchLabel}", found: ${[...foundMatchLabels].join(', ')}`,
  )
  process.exit(1)
}

console.log(`check-dist ok (1 aggregates bundle, matchLabel="${expectedMatchLabel}")`)
