import { describe, it, expect } from 'vitest'
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { resolve, join } from 'node:path'

function getVueFiles(dir: string): string[] {
  let results: string[] = []
  if (!dir) return results
  const list = readdirSync(dir)
  for (const file of list) {
    const filePath = join(dir, file)
    const stat = statSync(filePath)
    if (stat && stat.isDirectory()) {
      results = results.concat(getVueFiles(filePath))
    } else if (file.endsWith('.vue')) {
      results.push(filePath)
    }
  }
  return results
}

describe('Homepage Anti-AI-Slop Craftsmanship & Terroir Depth', () => {
  const homeCss = readFileSync(resolve(__dirname, '../assets/css/home-nocturne.css'), 'utf8')

  it('enforces Clean Utility focus rings and fast easing transitions on interactive homepage controls', () => {
    expect(homeCss).toContain('var(--ease-out)')
    expect(homeCss).toContain('outline: 2px solid var(--color-focus)')
  })

  it('eliminates infinite radar pulse animation gimmick on nearby discovery action', () => {
    expect(homeCss).not.toContain('animation: pulse')
    expect(homeCss).toContain('.hero-nearby')
  })

  it('prunes orphaned category-index, hub, and utility card CSS in favor of clean 4-section grids', () => {
    expect(homeCss).not.toContain('.home-category-index__card')
    expect(homeCss).not.toContain('.home-utility-card')
    expect(homeCss).not.toContain('.home-hub-card')
    expect(homeCss).toContain('.home-stays-trio')
    expect(homeCss).toContain('var(--color-action)')
  })

  it('strictly bans AI SaaS neon purple and cyan colors', () => {
    const bannedColors = [
      /#a855f7/i,
      /#8b5cf6/i,
      /#d946ef/i,
      /#7c3aed/i,
      /#00f0ff/i,
      /#00ffff/i,
    ]
    for (const pattern of bannedColors) {
      expect(homeCss).not.toMatch(pattern)
    }
  })

  it('eradicates decorative heritage stamp pill and sparkles from HomeFeatureDossier', () => {
    const dossierVue = readFileSync(resolve(__dirname, '../components/home/HomeFeatureDossier.vue'), 'utf8')
    expect(dossierVue).not.toContain('name="sparkle"')
    expect(dossierVue).not.toContain('home-feature-dossier__stamp')
  })

  it('enforces platform-wide eradication of AI sparkles across all Vue files', () => {
    const rootDir = resolve(__dirname, '..')
    const vueFiles = [
      ...getVueFiles(resolve(rootDir, 'components')),
      ...getVueFiles(resolve(rootDir, 'pages')),
      ...getVueFiles(resolve(rootDir, 'layouts')),
      resolve(rootDir, 'app.vue'),
      resolve(rootDir, 'error.vue'),
    ]

    const bannedPatterns = [
      /name=["']sparkles?["']/,
      /icon-name=["']sparkles?["']/,
      /icon:\s*["']sparkles?["']/,
      /auto_awesome/,
    ]

    for (const filePath of vueFiles) {
      const content = readFileSync(filePath, 'utf8')
      const relPath = filePath.replace(rootDir, '').replace(/^[\\/]/, '')
      if (relPath === 'components/IconLine.vue' || relPath === 'components\\IconLine.vue') continue
      for (const pattern of bannedPatterns) {
        expect(content, `File ${relPath} contains banned AI sparkle pattern ${pattern}!`).not.toMatch(pattern)
      }
    }
  })

  it('purges residual 4-pointed sparkle vector definition from IconLine.vue dictionary', () => {
    const iconLineSrc = readFileSync(resolve(__dirname, '../components/IconLine.vue'), 'utf8')
    expect(iconLineSrc).not.toMatch(/sparkles:\s*W\(/)
  })

  it('defines clean canvas and surface tokens without nocturne-b1 overrides on homepage', () => {
    expect(homeCss).not.toContain('[data-home-pilot="nocturne-b1"]')
    expect(homeCss).toContain('var(--color-canvas)')
    expect(homeCss).toContain('var(--color-surface)')
    expect(homeCss).toContain('var(--color-border)')
  })
})

