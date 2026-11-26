// @vitest-environment node

import { describe, expect, it } from 'vitest'
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { tmpdir } from 'node:os'
import { dirname, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

import { buildPolicyFingerprint } from '../server/utils/launch/launchEvidence'
import { parseLaunchRouteManifest } from '../server/utils/launch/launchRouteManifest'
import { parseAiDisclosure } from '../utils/aiDisclosure'
import {
  CACHE_PURGE_DECLARATION,
  validateReadinessManifest,
  validateReadinessManifestEvidence,
  type LaunchReadinessManifest,
} from '../server/utils/launch/readinessManifest'

const routeDigest = '1'.repeat(64)
const disclosureDigest = '2'.repeat(64)

type GeneratorModule = {
  auditCompiledRouteRules: (rules: Record<string, Record<string, unknown>>) => string[]
  auditPublicPrerenderFiles: (files: string[]) => string[]
  buildGeneratorPolicyFingerprint: (input: {
    routeRevision: string
    routeDigest: string
    disclosureRevision: string
    disclosureDigest: string
  }) => string
  readCompiledRouteRules: (outputRoot: string) => Record<string, Record<string, unknown>>
  readEmbeddedArtifactSources: (outputRoot: string, expected: {
    routeSource: Buffer
    disclosureSource: Buffer
  }) => { routeDigest: string; disclosureDigest: string }
  verifyServiceWorkerActivation: (source: string) => Promise<Record<string, unknown>>
  validateGeneratorRouteArtifact: (source: Buffer | string) => unknown
  validateGeneratorAiDisclosure: (source: Buffer | string) => unknown
  resolveSourceRevision: (options?: { env?: Record<string, string | undefined>; repositoryRoot?: string; gitCommand?: string }) => string
  writeLaunchReadinessManifest: (
    outputManifestPath: string,
    manifest: unknown,
    options?: {
      fsOps?: {
        writeFileSync: (path: string, data: string, options: Record<string, unknown>) => void
        renameSync: (source: string, destination: string) => void
        rmSync: (path: string, options: Record<string, unknown>) => void
      }
    },
  ) => void
}

type RouteArtifactFixture = Record<string, unknown> & {
  exact_routes: Array<Record<string, unknown>>
  dynamic_templates: Array<Record<string, unknown>>
}

type DisclosureArtifactFixture = Record<string, unknown> & {
  entity_ai: Record<string, unknown>
  placeholder: Record<string, unknown>
  forbidden_entity_image_claims: unknown[]
}

async function loadGenerator(): Promise<GeneratorModule> {
  return import(pathToFileURL(resolve(process.cwd(), 'scripts/generate-launch-readiness-manifest.mjs')).href) as Promise<GeneratorModule>
}

function withOutputFixture(sources: string[], check: (outputRoot: string) => void): void {
  const outputRoot = mkdtempSync(resolve(tmpdir(), 'vl360-readiness-'))
  const chunksRoot = resolve(outputRoot, 'server/chunks')
  mkdirSync(chunksRoot, { recursive: true })
  try {
    sources.forEach((source, index) => writeFileSync(resolve(chunksRoot, `${index}.mjs`), source, 'utf8'))
    check(outputRoot)
  } finally {
    rmSync(outputRoot, { recursive: true, force: true })
  }
}

const validManifest: LaunchReadinessManifest = {
  schema_version: 1,
  build_revision: 'a'.repeat(40),
  artifacts: {
    route_manifest: {
      revision: 'launch-indexing-policy-v1',
      sha256: routeDigest,
    },
    ai_disclosure: {
      revision: 'media-disclosure-v2',
      sha256: disclosureDigest,
    },
    policy_fingerprint: buildPolicyFingerprint({
      routeRevision: 'launch-indexing-policy-v1',
      routeDigest,
      disclosureRevision: 'media-disclosure-v2',
      disclosureDigest,
    }),
  },
  policy_route_classes: ['public-html', 'public-api', 'root-seo', 'internal-readiness'],
  compiled_cache_rules: [],
  public_prerender_files: [],
  service_worker: {
    version: 'vl360-launch-v1',
    rule_digest: '3'.repeat(64),
    cache_purge: { ...CACHE_PURGE_DECLARATION },
  },
}

function mutateCachePurge(
  manifest: LaunchReadinessManifest,
  mutation: 'missing' | 'wrong-retained-cache' | 'unverified',
): Record<string, unknown> {
  const serviceWorker = { ...manifest.service_worker }
  if (mutation === 'missing') {
    const { cache_purge: _cachePurge, ...withoutCachePurge } = serviceWorker
    return { ...manifest, service_worker: withoutCachePurge }
  }

  const cachePurge: Record<string, unknown> = { ...serviceWorker.cache_purge }
  if (mutation === 'wrong-retained-cache') {
    cachePurge.retained_cache_names = ['legacy-html-cache']
  } else {
    cachePurge.activation_verified = false
  }
  return { ...manifest, service_worker: { ...serviceWorker, cache_purge: cachePurge } }
}

describe('launch readiness manifest', () => {
  it('accepts the exact schema and canonical artifact evidence', () => {
    expect(validateReadinessManifest(validManifest)).toMatchObject({
      schema_version: 1,
      artifacts: {
        route_manifest: { revision: 'launch-indexing-policy-v1', sha256: expect.stringMatching(/^[a-f0-9]{64}$/) },
        ai_disclosure: { revision: 'media-disclosure-v2', sha256: expect.stringMatching(/^[a-f0-9]{64}$/) },
      },
    })
  })

  it('preserves canonical raw digests when validating final build evidence', () => {
    const validated = validateReadinessManifestEvidence(validManifest, {
      routeDigest,
      disclosureDigest,
      serviceWorkerDigest: '3'.repeat(64),
    })

    expect(validated.artifacts.route_manifest.sha256).toBe(routeDigest)
    expect(validated.artifacts.ai_disclosure.sha256).toBe(disclosureDigest)
    expect(validated.service_worker.rule_digest).toBe('3'.repeat(64))
  })

  it('rejects symbol and accessor keys instead of evaluating them', () => {
    const symbolCandidate = { ...validManifest, [Symbol('hidden')]: true }
    expect(() => validateReadinessManifest(symbolCandidate)).toThrow(/root keys mismatch/i)

    const accessorCandidate = { ...validManifest }
    Object.defineProperty(accessorCandidate, 'build_revision', {
      enumerable: true,
      get: () => 'a'.repeat(40),
    })
    expect(() => validateReadinessManifest(accessorCandidate)).toThrow(/root keys mismatch/i)
  })

  it.each([
    'source-revision',
    'A'.repeat(40),
    'a'.repeat(39),
    'a'.repeat(41),
  ])('rejects non-canonical build revision %s', (buildRevision) => {
    expect(() => validateReadinessManifest({
      ...validManifest,
      build_revision: buildRevision,
    })).toThrow(/build revision.*lowercase 40-hex/i)
  })

  it('rejects a policy-bearing prerender artifact', () => {
    expect(() => validateReadinessManifest({
      ...validManifest,
      public_prerender_files: ['public/index.html'],
    })).toThrow(/policy-bearing prerender/i)
  })

  it('requires the final service-worker digest', () => {
    expect(validateReadinessManifest(validManifest).service_worker.rule_digest).toMatch(/^[a-f0-9]{64}$/)
    expect(() => validateReadinessManifest({
      ...validManifest,
      service_worker: { ...validManifest.service_worker, rule_digest: 'not-a-digest' },
    })).toThrow(/service-worker.*digest/i)
  })

  it('requires both artifact revisions as well as digests', () => {
    expect(validateReadinessManifest(validManifest).artifacts).toMatchObject({
      route_manifest: { revision: 'launch-indexing-policy-v1', sha256: expect.stringMatching(/^[a-f0-9]{64}$/) },
      ai_disclosure: { revision: 'media-disclosure-v2', sha256: expect.stringMatching(/^[a-f0-9]{64}$/) },
    })
    expect(() => validateReadinessManifest({
      ...validManifest,
      artifacts: {
        ...validManifest.artifacts,
        route_manifest: { ...validManifest.artifacts.route_manifest, revision: '' },
      },
    })).toThrow(/artifact revision/i)
  })

  it('rejects a self-consistent manifest whose evidence is stale against the final build', () => {
    const staleRouteDigest = '4'.repeat(64)
    const staleManifest: LaunchReadinessManifest = {
      ...validManifest,
      artifacts: {
        ...validManifest.artifacts,
        route_manifest: { revision: 'launch-indexing-policy-v1', sha256: staleRouteDigest },
        policy_fingerprint: buildPolicyFingerprint({
          routeRevision: 'launch-indexing-policy-v1',
          routeDigest: staleRouteDigest,
          disclosureRevision: 'media-disclosure-v2',
          disclosureDigest,
        }),
      },
    }
    expect(() => validateReadinessManifestEvidence(staleManifest, {
      routeDigest,
      disclosureDigest,
      serviceWorkerDigest: '3'.repeat(64),
    })).toThrow(/stale route artifact/i)
  })

  it.each(['missing', 'wrong-retained-cache', 'unverified'] as const)(
    'rejects %s cache-purge declaration',
    (mutation) => {
      expect(() => validateReadinessManifest(mutateCachePurge(validManifest, mutation)))
        .toThrow(/cache purge/i)
    },
  )

  it('keeps the Node generator fingerprint in exact Task 9/20 parity', async () => {
    const generator = await loadGenerator()
    const input = {
      routeRevision: 'launch-indexing-policy-v1',
      routeDigest,
      disclosureRevision: 'media-disclosure-v2',
      disclosureDigest,
    }
    expect(generator.buildGeneratorPolicyFingerprint(input)).toBe(buildPolicyFingerprint(input))
  })

  it('accepts explicit false cache controls and rejects enabling values', async () => {
    const generator = await loadGenerator()
    expect(generator.auditCompiledRouteRules({
      '/dia-diem/**': { swr: false, isr: false, prerender: false, cache: false },
      '/_nuxt/**': { headers: { 'cache-control': 'public, max-age=31536000, immutable' } },
      '/maplibre-gl-loader.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl-shared.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl-worker.mjs': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/maplibre-gl.css': { headers: { 'cache-control': 'no-cache, must-revalidate' } },
      '/**': { headers: { 'X-Content-Type-Options': 'nosniff' } },
    })).toEqual([])

    for (const key of ['swr', 'isr', 'prerender', 'cache']) {
      for (const value of [true, 0, 60, {}]) {
        expect(() => generator.auditCompiledRouteRules({ '/dia-diem/**': { [key]: value } }))
          .toThrow(/compiled cache rule/i)
      }
    }
  })

  it('rejects compressed public HTML fail closed', async () => {
    const generator = await loadGenerator()
    expect(() => generator.auditPublicPrerenderFiles(['public/index.html.gz']))
      .toThrow(/policy-bearing prerender/i)
  })

  it('uses unique same-directory manifest temps and always cleans them up', async () => {
    const generator = await loadGenerator()
    const outputPath = resolve(tmpdir(), 'launch-readiness-manifest.json')
    const writtenTemps: string[] = []
    const removedTemps: string[] = []
    const fsOps = {
      writeFileSync: (path: string) => { writtenTemps.push(path) },
      renameSync: () => undefined,
      rmSync: (path: string) => { removedTemps.push(path) },
    }

    generator.writeLaunchReadinessManifest(outputPath, validManifest, { fsOps })
    generator.writeLaunchReadinessManifest(outputPath, validManifest, { fsOps })

    expect(writtenTemps).toHaveLength(2)
    expect(new Set(writtenTemps).size).toBe(2)
    expect(writtenTemps.every(path => dirname(path) === dirname(outputPath))).toBe(true)
    expect(removedTemps).toEqual(writtenTemps)
  })

  it.each(['write', 'rename'] as const)(
    'cleans the manifest temp after a %s failure',
    async (failure) => {
      const generator = await loadGenerator()
      const outputPath = resolve(tmpdir(), `launch-readiness-${failure}.json`)
      let temporaryPath = ''
      const removedTemps: string[] = []
      const fsOps = {
        writeFileSync: (path: string) => {
          temporaryPath = path
          if (failure === 'write') throw new Error('injected write failure')
        },
        renameSync: () => {
          if (failure === 'rename') throw new Error('injected rename failure')
        },
        rmSync: (path: string) => { removedTemps.push(path) },
      }

      expect(() => generator.writeLaunchReadinessManifest(outputPath, validManifest, { fsOps }))
        .toThrow(new RegExp(`injected ${failure} failure`))
      expect(temporaryPath).not.toBe('')
      expect(removedTemps).toEqual([temporaryPath])
    },
  )

  it('requires exactly one compiled Nitro inline-config marker', async () => {
    const generator = await loadGenerator()
    const configSource = `const _inlineRuntimeConfig = ${JSON.stringify({ nitro: { routeRules: {} } })};`
    withOutputFixture(['export default {}'], outputRoot => {
      expect(() => generator.readCompiledRouteRules(outputRoot)).toThrow(/exactly one compiled Nitro config/i)
    })
    withOutputFixture([`${configSource}\n${configSource}`], outputRoot => {
      expect(() => generator.readCompiledRouteRules(outputRoot)).toThrow(/exactly one compiled Nitro config/i)
    })
  })

  const routeManifestPath = () => (process.env.LAUNCH_INDEXING_POLICY_FILE
    ? resolve(process.env.LAUNCH_INDEXING_POLICY_FILE)
    : resolve(process.cwd(), '../config/launch-indexing-policy.json'))

  it('rejects built-server artifact bytes that differ from the root artifacts', async () => {
    const generator = await loadGenerator()
    const routeSource = readFileSync(routeManifestPath())
    const disclosureSource = readFileSync(resolve(process.cwd(), '../config/ai-disclosure.json'))
    const staleSource = [
      `const disclosureArtifactSource = ${JSON.stringify(disclosureSource.toString('utf8'))};`,
      `const routeArtifactSource = ${JSON.stringify(`${routeSource.toString('utf8')} `)};`,
    ].join('\n')
    withOutputFixture([staleSource], outputRoot => {
      expect(() => generator.readEmbeddedArtifactSources(outputRoot, { routeSource, disclosureSource }))
        .toThrow(/embedded route artifact.*mismatch/i)
    })
  })

  it('executes the final worker activation and reads its exact frozen declaration', async () => {
    const generator = await loadGenerator()
    const source = readFileSync(resolve(process.cwd(), 'public/sw.js'), 'utf8')
    await expect(generator.verifyServiceWorkerActivation(source)).resolves.toMatchObject(CACHE_PURGE_DECLARATION)
  })

  it('rejects a final worker whose lexical version differs from the reviewed cache version', async () => {
    const generator = await loadGenerator()
    const source = readFileSync(resolve(process.cwd(), 'public/sw.js'), 'utf8')
      .replace("const CACHE_VERSION = 'vl360-launch-v1'", "const CACHE_VERSION = 'vl360-launch-v2'")
    await expect(generator.verifyServiceWorkerActivation(source)).rejects.toThrow(/service-worker version/i)
  })

  it('rejects same-revision route artifacts with invalid schema, keys, types, or semantics', async () => {
    const generator = await loadGenerator()
    const canonical = JSON.parse(readFileSync(routeManifestPath(), 'utf8')) as RouteArtifactFixture
    const mutations = [
      { ...canonical, extra: true },
      { ...canonical, canonical_origin: 'https://example.test' },
      { ...canonical, exact_routes: [{ ...canonical.exact_routes[0], sitemap: 'true' }] },
      { ...canonical, dynamic_templates: [{ ...canonical.dynamic_templates[0], template: '/dia-diem/{id}/{id}' }] },
    ]
    for (const candidate of mutations) {
      const source = JSON.stringify(candidate)
      expect(() => parseLaunchRouteManifest(candidate)).toThrow()
      expect(() => generator.validateGeneratorRouteArtifact(source)).toThrow()
    }
  })

  it('rejects same-revision AI disclosure artifacts with invalid schema, keys, types, or semantics', async () => {
    const generator = await loadGenerator()
    const canonical = JSON.parse(readFileSync(resolve(process.cwd(), '../config/ai-disclosure.json'), 'utf8')) as DisclosureArtifactFixture
    const mutations = [
      { ...canonical, extra: true },
      { ...canonical, entity_ai: { ...canonical.entity_ai, short_label: 42 } },
      { ...canonical, placeholder: { ...canonical.placeholder, accessible_description_key: null } },
      { ...canonical, forbidden_entity_image_claims: [...canonical.forbidden_entity_image_claims].reverse() },
    ]
    for (const candidate of mutations) {
      const source = JSON.stringify(candidate)
      expect(() => parseAiDisclosure(candidate)).toThrow()
      expect(() => generator.validateGeneratorAiDisclosure(source)).toThrow()
    }
  })

  it('resolves source revision from explicit env, then git, and fails without either', async () => {
    const generator = await loadGenerator()
    const buildRevision = 'a'.repeat(40)
    const gitRevision = 'b'.repeat(40)
    const sourceRevision = 'c'.repeat(40)
    expect(generator.resolveSourceRevision({
      env: { BUILD_REVISION: buildRevision, GIT_COMMIT: gitRevision, SOURCE_REVISION: sourceRevision },
      repositoryRoot: resolve(process.cwd(), '..'),
    })).toBe(buildRevision)
    expect(generator.resolveSourceRevision({
      env: { GIT_COMMIT: gitRevision, SOURCE_REVISION: sourceRevision },
      repositoryRoot: resolve(process.cwd(), '..'),
    })).toBe(gitRevision)

    const repositoryRoot = resolve(process.cwd(), '..')
    const expectedHead = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: repositoryRoot, encoding: 'utf8' }).trim()
    expect(generator.resolveSourceRevision({ env: {}, repositoryRoot })).toBe(expectedHead)

    const noGitRoot = mkdtempSync(resolve(tmpdir(), 'vl360-no-git-'))
    try {
      expect(() => generator.resolveSourceRevision({
        env: {},
        repositoryRoot: noGitRoot,
        gitCommand: 'git-command-that-does-not-exist',
      }))
        .toThrow(/source revision/i)
    } finally {
      rmSync(noGitRoot, { recursive: true, force: true })
    }
  })

  it('runs the readiness generator only after nuxt build', () => {
    const packageJson = JSON.parse(readFileSync(resolve(process.cwd(), 'package.json'), 'utf8')) as {
      scripts?: Record<string, string>
    }
    expect(packageJson.scripts?.build).toBe('nuxt build && node scripts/generate-launch-readiness-manifest.mjs')
  })
})
