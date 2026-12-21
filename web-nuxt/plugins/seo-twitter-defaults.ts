import { defineNuxtPlugin, injectHead } from '#imports'
import { PROVINCE_CONFIG } from '~/utils/provinceConfig'

export default defineNuxtPlugin(() => {
  const head = injectHead()
  if (!head) return

  const defaultTitle = PROVINCE_CONFIG.identity.seoTitle
  const defaultDesc = PROVINCE_CONFIG.identity.ogDescription

  head.use({
    key: 'vl360-twitter-defaults',
    hooks: {
      'tags:afterResolve'(ctx) {
        let pageTitle = ''
        let ogTitle = ''
        let pageDesc = ''
        let ogDesc = ''
        let twitterTitleTag: (typeof ctx.tags)[number] | undefined
        let twitterDescTag: (typeof ctx.tags)[number] | undefined

        for (const tag of ctx.tags) {
          if (tag.tag === 'title' && typeof tag.textContent === 'string' && tag.textContent.trim()) {
            pageTitle = tag.textContent.trim()
          } else if (tag.tag === 'meta') {
            const prop = tag.props?.property
            const name = tag.props?.name
            const content = typeof tag.props?.content === 'string' ? tag.props.content.trim() : ''
            if (prop === 'og:title' && content) ogTitle = content
            else if (prop === 'og:description' && content) ogDesc = content
            else if (name === 'description' && content) pageDesc = content
            else if (name === 'twitter:title') twitterTitleTag = tag
            else if (name === 'twitter:description') twitterDescTag = tag
          }
        }

        const resolvedTitle = ogTitle || pageTitle
        if (twitterTitleTag && resolvedTitle && twitterTitleTag.props.content === defaultTitle && resolvedTitle !== defaultTitle) {
          twitterTitleTag.props.content = resolvedTitle
        }

        const resolvedDesc = ogDesc || pageDesc
        if (twitterDescTag && resolvedDesc && twitterDescTag.props.content === defaultDesc && resolvedDesc !== defaultDesc) {
          twitterDescTag.props.content = resolvedDesc
        }
      },
    },
  })
})
