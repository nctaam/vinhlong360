import { describe, expect, it } from 'vitest'
import { mountSuspended } from '@nuxt/test-utils/runtime'
import FramedDossier from '../components/FramedDossier.vue'

describe('Framed Dossier foundation', () => {
  it('renders only supplied anatomy and exposes one primary action slot', async () => {
    const wrapper = await mountSuspended(FramedDossier, {
      props: { eyebrow: 'MANG THÍT', title: 'Một buổi bên lò gốm' },
      slots: {
        summary: '<p>Thông tin có nguồn.</p>',
        action: '<button>Chỉ đường</button>',
      },
    })
    expect(wrapper.find('[data-dossier-eyebrow]').text()).toBe('MANG THÍT')
    expect(wrapper.find('[data-dossier-title]').text()).toContain('Một buổi bên lò gốm')
    expect(wrapper.findAll('button')).toHaveLength(1)
    expect(wrapper.find('[data-dossier-media]').exists()).toBe(false)
  })
})
