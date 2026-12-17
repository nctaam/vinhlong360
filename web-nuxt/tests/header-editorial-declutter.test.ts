import { mountSuspended } from '@nuxt/test-utils/runtime'
import { describe, expect, it } from 'vitest'
import SearchAutocomplete from '../components/SearchAutocomplete.vue'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Header Editorial De-clutter - Task 1: Compact Search Capsule', () => {
  it('renders search autocomplete with refined compact proportions and kbd hint', async () => {
    const wrapper = await mountSuspended(SearchAutocomplete)
    expect(wrapper.find('input[type="search"]').exists()).toBe(true)
    expect(wrapper.find('.search-kbd-hint').exists()).toBe(true)
    expect(wrapper.find('.search-kbd-hint').text()).toBe('/')
  })

  it('enforces >=44px height and non-truncating adaptive width in shell.css', () => {
    const css = readFileSync(resolve(__dirname, '../assets/css/shell.css'), 'utf8')
    expect(css).toMatch(/\.public-shell-search\s+input\s*\{[^}]*height:\s*44px;/)
    expect(css).toMatch(/\.public-shell-search\s+input\s*\{[^}]*min-height:\s*44px;/)
    expect(css).toMatch(/\.public-shell-search\s*\{[^}]*max-width:\s*(?:185|220)px;/)
  })
})

describe('Header Editorial De-clutter - Task 2: Seamless Editorial Navigation', () => {
  it('uses clean inline nav links and prunes dead catalog-button CSS', () => {
    const css = readFileSync(resolve(__dirname, '../assets/css/shell.css'), 'utf8')
    expect(css).toMatch(/\.public-shell-inline-nav\s*\{[^}]*gap:\s*2px;/)
    expect(css).not.toContain('.public-shell-catalog-button')
    expect(css).toContain('--radius-control')
  })
})

describe('Header Editorial De-clutter - Task 3: Quiet Utility Cluster', () => {
  it('equips auth area with optical divider and ghost login button in shell.css', () => {
    const css = readFileSync(resolve(__dirname, '../assets/css/shell.css'), 'utf8')
    expect(css).toMatch(/\.header-divider\s*\{[^}]*width:\s*1px;/)
    expect(css).toMatch(/\.public-shell-command-row\s+\.auth-btn\s*\{[^}]*background:\s*transparent;/)
  })
})



