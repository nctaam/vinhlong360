import { mountSuspended } from '@nuxt/test-utils/runtime'
import { existsSync } from 'node:fs'
import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { defineComponent, h } from 'vue'
import { afterEach, describe, expect, it } from 'vitest'
import EntityCard from '../components/EntityCard.vue'

const wrappers: Array<{ unmount: () => void }> = []
const stylesheets: HTMLStyleElement[] = []

function styleBlocks(source: string) {
  return [...source.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>/gi)].map(match => match[1]).join('\n')
}

async function installCatalogStyles() {
  const [variables, bridge, entityCard] = await Promise.all([
    readFile(resolve(import.meta.dirname, '../assets/css/variables.css'), 'utf8'),
    readFile(resolve(import.meta.dirname, '../assets/css/tri-region-color.css'), 'utf8'),
    readFile(resolve(import.meta.dirname, '../components/EntityCard.vue'), 'utf8'),
  ])
  const stylesheet = document.createElement('style')
  stylesheet.textContent = [variables, bridge, styleBlocks(entityCard)].join('\n')
  document.head.append(stylesheet)
  stylesheets.push(stylesheet)
}

function catalogHarness(options: {
  className?: string
  triRegion?: boolean
  recipe?: boolean
  tokens?: Record<string, string>
}) {
  return defineComponent({
    setup: () => () => h('main', {
      class: options.className,
      'data-color-system': options.triRegion ? 'tri-region-v1' : undefined,
      'data-page-recipe': options.triRegion ? 'homepage' : undefined,
      'data-material-accent': options.triRegion ? 'clay' : undefined,
      style: options.tokens,
    }, [
      h(EntityCard, {
        entity: { id: 'entity-focus', type: 'craft_village', name: 'Thẻ kiểm tra' },
        colorRecipe: options.recipe ? 'tri-region-v1' : undefined,
      }),
    ]),
  })
}

afterEach(() => {
  for (const wrapper of wrappers.splice(0)) wrapper.unmount()
  for (const stylesheet of stylesheets.splice(0)) stylesheet.remove()
})

describe('Catalog Tri-Region backward compatibility', () => {
  it('pruned orphaned CatalogSpotlight and CatalogInterstitial components in Wave v16', () => {
    expect(existsSync(resolve(import.meta.dirname, '../components/CatalogSpotlight.vue'))).toBe(false)
    expect(existsSync(resolve(import.meta.dirname, '../components/CatalogInterstitial.vue'))).toBe(false)
  })

  it('keeps a no-prop EntityCard on the Homepage legacy primary cascade while recipe focus stays semantic', async () => {
    await installCatalogStyles()
    const Harness = catalogHarness({
      triRegion: true,
      recipe: false,
      tokens: {
        '--color-action': 'rgb(7, 85, 98)',
        '--color-action-rgb': '7, 85, 98',
        '--color-focus': 'rgb(7, 85, 98)',
      },
    })
    const wrapper = await mountSuspended(Harness, { attachTo: document.body })
    wrappers.push(wrapper)

    const legacyLink = wrapper.get<HTMLElement>('.card-body-link').element
    legacyLink.focus()
    expect(getComputedStyle(legacyLink).outlineColor).toBe('rgb(7, 85, 98)')

    const RecipeHarness = catalogHarness({
      triRegion: true,
      recipe: true,
      tokens: {
        '--color-action': 'rgb(7, 85, 98)',
        '--color-action-rgb': '7, 85, 98',
        '--color-focus': 'rgb(7, 85, 98)',
      },
    })
    const recipeWrapper = await mountSuspended(RecipeHarness, { attachTo: document.body })
    wrappers.push(recipeWrapper)
    const recipeLink = recipeWrapper.get<HTMLElement>('.card-body-link').element
    recipeLink.focus()
    expect(getComputedStyle(recipeLink).outlineColor).toBe('rgb(7, 85, 98)')
  })
})
