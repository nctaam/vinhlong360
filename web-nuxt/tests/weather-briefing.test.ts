import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

describe('Nuxt Nitro routeRules — root proxy routes', () => {
  it('khai báo proxy cho route gốc /weather, /chat, /feedback tránh 307 -> 502', () => {
    const nuxtConfig = readFileSync(resolve(process.cwd(), 'nuxt.config.ts'), 'utf8')
    for (const prefix of ['/weather', '/chat', '/feedback']) {
      expect(nuxtConfig).toContain(`'${prefix}': { proxy: \`\${apiBase}${prefix}\` }`)
      expect(nuxtConfig).toContain(`'${prefix}/**': { proxy: \`\${apiBase}${prefix}/**\` }`)
    }
  })
})
