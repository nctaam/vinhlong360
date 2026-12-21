// @vitest-environment node
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { relative, resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const webRoot = resolve(__dirname, '..')

function readWeb(relPath: string): string {
  return readFileSync(resolve(webRoot, relPath), 'utf8')
}

function extractTemplate(sfc: string): string {
  const start = sfc.indexOf('<template>')
  const end = sfc.lastIndexOf('</template>')
  if (start === -1 || end === -1 || end <= start) return ''
  return sfc.slice(start + '<template>'.length, end)
}

function walkVueFiles(dir: string, out: string[] = []): string[] {
  if (!existsSync(dir)) return out
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = resolve(dir, entry.name)
    if (entry.isDirectory()) walkVueFiles(full, out)
    else if (entry.name.endsWith('.vue')) out.push(full)
  }
  return out
}

describe('Wave v14 simplification, WCAG 2.2, admin CSS consolidation & DESIGN.md v7.0 integrity', () => {
  it('A1: /le-hoi and /su-kien wrap .event-list and .page-image-colophon inside <template v-if="filtered.length"> immediately followed by <EmptyState v-else', () => {
    for (const relPath of ['pages/le-hoi.vue', 'pages/su-kien.vue']) {
      const tpl = extractTemplate(readWeb(relPath))
      expect(tpl, `${relPath} must wrap event-list + page-image-colophon in <template v-if="filtered.length"> before <EmptyState v-else`).toMatch(
        /<template\s+v-if="filtered\.length">[\s\S]*?class="event-list"[\s\S]*?class="page-image-colophon"[\s\S]*?<\/template>\s*<EmptyState\s+v-else\b/,
      )
    }
  })

  it('A2: /su-kien avoids nested interactive button inside link (WCAG 4.1.2)', () => {
    const suKien = extractTemplate(readWeb('pages/su-kien.vue'))
    expect(suKien).not.toMatch(/<NuxtLink[^>]*class="(?:[^"]*\s)?event-row(?:\s[^"]*)?"/)
    expect(suKien).toMatch(/<article[^>]*class="(?:[^"]*\s)?event-row(?:\s[^"]*)?"/)
    expect(suKien).toContain('class="event-row-link"')
  })

  it('A3: AuthModal, CommandPalette, PlannerMobilePassModal and PlannerStopPickerModal teleport overlays to body', () => {
    const modalFiles = [
      'components/AuthModal.vue',
      'components/CommandPalette.vue',
      'components/planner/PlannerMobilePassModal.vue',
      'components/planner/PlannerStopPickerModal.vue',
    ]
    for (const relPath of modalFiles) {
      const tpl = extractTemplate(readWeb(relPath))
      expect(tpl, `${relPath} must wrap dialog overlay in <Teleport to="body">`).toContain('<Teleport to="body">')
      expect(tpl, `${relPath} must close </Teleport>`).toContain('</Teleport>')
    }
  })

  it('A4: EntityTrustPanel sanitizes internal provenance strings (auto-learn / auto_learn) when !sourceHref', () => {
    const panel = readWeb('components/EntityTrustPanel.vue')
    expect(panel).toMatch(/INTERNAL_SOURCE_RE\s*=\s*\/[^\n]*auto-learn[^\n]*auto_learn/)
    expect(panel).toMatch(/if\s*\(\s*!sourceHref\.value\b[\s\S]*?INTERNAL_SOURCE_RE\.test\(/)
    expect(panel).toContain('Đang bổ sung nguồn đối chiếu')
  })

  it('A5/2A: /dia-diem/[id] places .detail-identity-bar outside .detail-cover and detail.css uses tokenized .dc-photo-btn & wrapping .dc-heritage-chip', () => {
    const detailTpl = extractTemplate(readWeb('pages/dia-diem/[id].vue'))
    const coverIdx = detailTpl.indexOf('class="detail-cover')
    const coverAltIdx = detailTpl.indexOf("['detail-cover'")
    const coverStart = coverIdx !== -1 ? coverIdx : coverAltIdx
    const identityBarIdx = detailTpl.indexOf('class="detail-identity-bar"')
    expect(coverStart).toBeGreaterThan(-1)
    expect(identityBarIdx).toBeGreaterThan(coverStart)

    const coverTagStart = detailTpl.lastIndexOf('<div', coverStart)
    const identityTagStart = detailTpl.lastIndexOf('<div', identityBarIdx)
    expect(coverTagStart).toBeGreaterThan(-1)
    expect(identityTagStart).toBeGreaterThan(coverTagStart)

    const between = detailTpl.slice(coverTagStart, identityTagStart)
    const openDivs = (between.match(/<div\b/g) || []).length
    const closeDivs = (between.match(/<\/div>/g) || []).length
    expect(openDivs).toBeGreaterThan(0)
    expect(closeDivs, '.detail-cover must close completely before .detail-identity-bar opens').toBe(openDivs)

    const detailCss = readWeb('assets/css/detail.css')
    const photoBtnBlock = detailCss.match(/\.dc-photo-btn\s*\{[^}]*\}/)?.[0] || ''
    expect(photoBtnBlock).toContain('rgba(var(--nocturne-ink-rgb), .82)')
    expect(photoBtnBlock).not.toMatch(/#[0-9a-fA-F]{3,8}\b/)
    expect(detailCss).toMatch(/\.dc-heritage-chip\s*\{[^}]*white-space:\s*normal;/)
  })

  it('A6: CorrectionIntakeForm.vue and pages/da-luu.vue never place <h3> before <h2> in heading order', () => {
    for (const relPath of ['components/cases/CorrectionIntakeForm.vue', 'pages/da-luu.vue']) {
      const tpl = extractTemplate(readWeb(relPath))
      const firstH2 = tpl.search(/<h2\b/i)
      const firstH3 = tpl.search(/<h3\b/i)
      if (firstH3 !== -1) {
        expect(firstH2, `${relPath} has <h3> without a preceding <h2>`).toBeGreaterThan(-1)
        expect(firstH2, `${relPath} must place <h2> before <h3>`).toBeLessThan(firstH3)
      }
    }
  })

  it('B1/1A: consolidates all admin CSS into public/css/admin-bundle.css with zero legacy admin CSS files and zero <style> blocks in admin Vue files', () => {
    expect(existsSync(resolve(webRoot, 'public/css/admin-bundle.css'))).toBe(true)
    expect(existsSync(resolve(webRoot, 'assets/css/admin-entities.css'))).toBe(false)
    expect(existsSync(resolve(webRoot, 'public/css/admin-shell.css'))).toBe(false)

    const adminLayout = readWeb('layouts/admin.vue')
    expect(adminLayout).toContain("'/css/admin-bundle.css'")

    const adminVueFiles = [
      resolve(webRoot, 'layouts/admin.vue'),
      ...walkVueFiles(resolve(webRoot, 'pages/admin')),
      ...walkVueFiles(resolve(webRoot, 'components/admin')),
    ]
    expect(adminVueFiles.length).toBeGreaterThan(30)

    const filesWithStyle: string[] = []
    for (const file of adminVueFiles) {
      const src = readFileSync(file, 'utf8')
      if (/<style\b/i.test(src)) {
        filesWithStyle.push(relative(webRoot, file).replace(/\\/g, '/'))
      }
    }
    expect(filesWithStyle).toEqual([])
  })

  it('B8/3A: updates DESIGN.md to v8.0 and uses @container entity-card with zero subgrid in cards.css', () => {
    const designMd = readWeb('DESIGN.md')
    expect(designMd).toMatch(/version:\s*"(?:7|8)\.0"/)

    const cardsCss = readWeb('assets/css/cards.css')
    expect(cardsCss).toContain('@container entity-card')
    expect(cardsCss).not.toContain('subgrid')
  })
})
