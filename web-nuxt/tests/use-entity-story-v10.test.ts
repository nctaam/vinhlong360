import { describe, expect, it } from 'vitest'
import { entityStoryTeaser } from '../composables/useEntityStory'

describe('useEntityStory v10 narrative hygiene', () => {
  it('does not truncate first sentence at Vietnamese abbreviation TP.', () => {
    const out = entityStoryTeaser(
      {
        name: 'Quán Tôm Càng Xanh Hai Lúa',
        type: 'dish',
        description: 'Quán phục vụ tôm càng xanh sông nước, đi từ TP. Vĩnh Long qua phà là tới.',
      },
      { includeProvenancePrefix: false },
    )
    expect(out).not.toMatch(/TP\.$/)
    expect(out).toContain('TP. Vĩnh Long qua phà là tới.')
  })

  it('never starts a teaser with lowercase "là..." after stripping the entity name', () => {
    const out = entityStoryTeaser(
      {
        name: 'Tàu hủ ky Mỹ Hòa chiên giòn',
        type: 'dish',
        summary: 'Tàu hủ ky Mỹ Hòa chiên giòn là món ngon biểu tượng của ẩm thực thanh đạm Vĩnh Long.',
      },
      { includeProvenancePrefix: false },
    )
    expect(out).toBe('Món ngon biểu tượng của ẩm thực thanh đạm Vĩnh Long.')
  })

  it('strips leading name before verbs giữ and được', () => {
    const stayA = entityStoryTeaser(
      {
        name: 'Homestay Bảy Thới',
        type: 'accommodation',
        summary: 'Homestay Bảy Thới giữ vẹn nguyên nét nhà vườn ven sông.',
      },
      { includeProvenancePrefix: false },
    )
    const stayB = entityStoryTeaser(
      {
        name: 'Homestay Làng Bè',
        type: 'accommodation',
        summary: 'Homestay Làng Bè được dựng trên mặt nước êm đềm.',
      },
      { includeProvenancePrefix: false },
    )
    expect(stayA).toBe('Giữ vẹn nguyên nét nhà vườn ven sông.')
    expect(stayB).toBe('Được dựng trên mặt nước êm đềm.')
  })

  it('prefers clean summary over description containing legacy numbered ward address', () => {
    const out = entityStoryTeaser(
      {
        name: 'Quán Cơm Chay Lạc Viên',
        type: 'dish',
        description: 'Nhà hàng tại 3 Phạm Hùng, phường 2 TP. Vĩnh Long.',
        summary: 'Không gian cơm chay thanh đạm tại phường Long Châu.',
      },
      { includeProvenancePrefix: false },
    )
    expect(out).toBe('Không gian cơm chay thanh đạm tại phường Long Châu.')
  })
})
