import { resolve } from 'node:path'
import { defineVitestConfig } from '@nuxt/test-utils/config'
import { configDefaults } from 'vitest/config'
import { PROVINCE_TEST_FILES } from './tests/testSuites.mjs'

const provinceConfigOverride = process.env.PROVINCE_CONFIG_FILE
  ? resolve(process.env.PROVINCE_CONFIG_FILE)
  : undefined
const launchPolicyOverride = process.env.LAUNCH_INDEXING_POLICY_FILE
  ? resolve(process.env.LAUNCH_INDEXING_POLICY_FILE)
  : undefined

export default defineVitestConfig({
  plugins: provinceConfigOverride || launchPolicyOverride
    ? [
        {
          name: 'province-config-override',
          enforce: 'pre' as const,
          resolveId(source: string) {
            if (
              provinceConfigOverride
              && (source === '#province-config' || /(?:^|[\\/])config[\\/]province\.config\.json$/.test(source))
            ) {
              return provinceConfigOverride
            }
            if (launchPolicyOverride) {
              if (
                source === '#launch-config/launch-indexing-policy.json?raw'
                || /(?:^|[\\/])config[\\/]launch-indexing-policy\.json\?raw$/.test(source)
              ) {
                return `${launchPolicyOverride}?raw`
              }
              if (
                source === '#launch-config/launch-indexing-policy.json'
                || /(?:^|[\\/])config[\\/]launch-indexing-policy\.json$/.test(source)
              ) {
                return launchPolicyOverride
              }
            }
            return null
          },
        },
      ]
    : [],
  test: {
    environment: 'nuxt',
    testTimeout: 30_000,
    hookTimeout: 30_000,
    exclude: [
      ...configDefaults.exclude,
      ...PROVINCE_TEST_FILES.map(file => `tests/${file}`),
    ],
    environmentOptions: {
      nuxt: {
        domEnvironment: 'happy-dom',
      },
    },
  },
})
