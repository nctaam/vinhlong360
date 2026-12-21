<template>
  <section
    class="ward-terroir-digest"
    data-ward-terroir-digest
    :data-material-accent="accent"
    :aria-labelledby="headingId"
  >
    <header class="ward-terroir-digest__header">
      <h2 :id="headingId" class="ward-terroir-digest__title">
        Thông tin địa phương và lưu ý đi lại · {{ placeName }}
      </h2>
      <p class="ward-terroir-digest__dek">
        Đặc sản OCOP tiêu biểu, lưu ý di chuyển và số liên hệ khẩn cấp tại địa bàn.
      </p>
    </header>

    <div class="ward-terroir-digest__grid">
      <!-- Cột 1: Đặc sản và OCOP -->
      <article class="ward-terroir-digest__card ward-terroir-digest__card--ocop">
        <div class="ward-terroir-digest__card-head">
          <span class="ward-terroir-digest__card-icon" aria-hidden="true">
            <IconLine name="award" />
          </span>
          <div class="ward-terroir-digest__head-text">
            <span class="ward-terroir-digest__kicker">Nông sản và thủ công</span>
            <h3 class="ward-terroir-digest__card-title">Đặc sản và OCOP chủ lực</h3>
          </div>
        </div>

        <ul class="ward-terroir-digest__spec-list">
          <li v-for="(spec, idx) in terroirSpecs" :key="idx" class="ward-terroir-digest__spec-item">
            <div class="ward-terroir-digest__spec-top">
              <strong class="ward-terroir-digest__spec-name">{{ spec.title }}</strong>
              <div class="ward-terroir-digest__spec-badges">
                <span v-if="spec.season" class="ward-terroir-digest__season-tag">
                  <IconLine name="calendar" aria-hidden="true" />
                  <span>{{ spec.season }}</span>
                </span>
                <span v-if="spec.badge" class="ward-terroir-digest__tag">{{ spec.badge }}</span>
              </div>
            </div>
            <p class="ward-terroir-digest__spec-desc">{{ spec.desc }}</p>
          </li>
        </ul>
      </article>

      <!-- Cột 2: Di chuyển và đường sông -->
      <article class="ward-terroir-digest__card ward-terroir-digest__card--transit">
        <div class="ward-terroir-digest__card-head">
          <span class="ward-terroir-digest__card-icon" aria-hidden="true">
            <IconLine name="route" />
          </span>
          <div class="ward-terroir-digest__head-text">
            <span class="ward-terroir-digest__kicker">{{ transitGuide.kicker }}</span>
            <h3 class="ward-terroir-digest__card-title">Di chuyển và lưu ý đường sông</h3>
          </div>
        </div>

        <div class="ward-terroir-digest__transit-body">
          <p class="ward-terroir-digest__transit-text">{{ transitGuide.detail }}</p>

          <div class="ward-terroir-digest__transit-pills">
            <span class="ward-terroir-digest__pill">
              <IconLine name="bike" aria-hidden="true" />
              <span>{{ transitGuide.vehicle }}</span>
            </span>
            <span class="ward-terroir-digest__pill">
              <IconLine name="droplet" aria-hidden="true" />
              <span>{{ transitGuide.tide }}</span>
            </span>
          </div>
        </div>
      </article>

      <!-- Cột 3: Hỗ trợ khẩn cấp và đường dây nóng -->
      <article class="ward-terroir-digest__card ward-terroir-digest__card--rescue">
        <div class="ward-terroir-digest__card-head">
          <span class="ward-terroir-digest__card-icon" aria-hidden="true">
            <IconLine name="shield" />
          </span>
          <div class="ward-terroir-digest__head-text">
            <span class="ward-terroir-digest__kicker">Trực ban địa phương</span>
            <h3 class="ward-terroir-digest__card-title">Đường dây nóng 24/7</h3>
          </div>
        </div>

        <div class="ward-terroir-digest__contacts">
          <div class="ward-terroir-digest__contact-row">
            <div class="ward-terroir-digest__contact-meta">
              <span class="ward-terroir-digest__contact-label">Công an địa bàn</span>
              <span class="ward-terroir-digest__contact-sub">Trực ban an ninh trật tự</span>
            </div>
            <a
              :href="telHref(policePhone)"
              class="ward-terroir-digest__call-btn"
              data-contact-action="phone"
              data-contact-surface="ward-detail"
              data-contact-outcome="navigation"
              :data-contact-entity-id="place.id"
              :aria-label="`Gọi công an ${placeName}: ${policePhone}`"
              @click="trackContactView(place.id, 'phone')"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ policePhone }}</span>
            </a>
          </div>

          <div class="ward-terroir-digest__contact-row">
            <div class="ward-terroir-digest__contact-meta">
              <span class="ward-terroir-digest__contact-label">{{ supportHotline.name }}</span>
              <span class="ward-terroir-digest__contact-sub">Hỗ trợ thông tin và sự cố</span>
            </div>
            <a
              :href="telHref(supportHotlineTel)"
              class="ward-terroir-digest__call-btn"
              data-contact-action="phone"
              data-contact-surface="ward-detail"
              data-contact-outcome="navigation"
              :data-contact-entity-id="`${PROVINCE_STORAGE_PREFIX}-helpline`"
              :aria-label="`Gọi ${supportHotline.name}: ${supportHotline.phone}`"
              @click="trackContactView(`${PROVINCE_STORAGE_PREFIX}-helpline`, 'phone')"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ supportHotline.phone }}</span>
            </a>
          </div>

          <div v-if="healthPhone" class="ward-terroir-digest__contact-row">
            <div class="ward-terroir-digest__contact-meta">
              <span class="ward-terroir-digest__contact-label">Trạm Y tế địa bàn</span>
              <span class="ward-terroir-digest__contact-sub">Sơ cấp cứu và y tế dự phòng</span>
            </div>
            <a
              :href="telHref(healthPhone)"
              class="ward-terroir-digest__call-btn"
              data-contact-action="phone"
              data-contact-surface="ward-detail"
              data-contact-outcome="navigation"
              :data-contact-entity-id="place.id"
              :aria-label="`Gọi Trạm Y tế ${placeName}: ${healthPhone}`"
              @click="trackContactView(place.id, 'phone')"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>{{ healthPhone }}</span>
            </a>
          </div>

          <div class="ward-terroir-digest__contact-row">
            <div class="ward-terroir-digest__contact-meta">
              <span class="ward-terroir-digest__contact-label">Cấp cứu y tế và cứu nạn</span>
              <span class="ward-terroir-digest__contact-sub">Điều phối 115 / BV Đa khoa</span>
            </div>
            <a
              :href="telHref('115')"
              class="ward-terroir-digest__call-btn ward-terroir-digest__call-btn--urgent"
              data-contact-action="phone"
              data-contact-surface="ward-detail"
              data-contact-outcome="navigation"
              data-contact-entity-id="medical-115"
              aria-label="Gọi Cấp cứu Y tế 115"
              @click="trackContactView('medical-115', 'phone')"
            >
              <IconLine name="phone" aria-hidden="true" />
              <span>115</span>
            </a>
          </div>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, useId } from 'vue'
import { trackContactView } from '~/composables/useContactBeacon'
import { telHref } from '~/utils/safe'
import { PROVINCE_CONFIG, PROVINCE_EMERGENCY_HOTLINES, PROVINCE_STORAGE_PREFIX } from '~/utils/provinceConfig'

interface PlaceInput {
  id: string
  name: string
  area?: string
  legacyArea?: string
  level?: string
  attributes?: Record<string, any>
}

const props = defineProps<{
  place: PlaceInput
}>()

const instanceId = useId().replace(/[^A-Za-z0-9_-]+/g, '-')
const headingId = `ward-terroir-heading-${instanceId}`

const placeName = computed(() => props.place?.name || 'Xã/Phường')
const areaKey = computed(() => props.place?.area || '')
const attrs = computed(() => (props.place?.attributes || {}) as Record<string, any>)

function slugifyLocality(raw: string): string {
  return raw
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[đĐ]/g, 'd')
    .toLowerCase()
    .replace(/^(tp\.?|tx\.?|h\.?|huyen|thi xa|thanh pho)\s+/i, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
}

// Sau sáp nhập 07/2025, `place.area` là 1 trong 3 khu vực ('vinh-long' | 'ben-tre' | 'tra-vinh'),
// còn tiểu vùng cũ (Mang Thít, Bình Minh, Trà Ôn…) nằm ở `legacyArea` hoặc `attributes.former_district`.
const localityKey = computed(() => {
  const legacy = props.place?.legacyArea || (typeof attrs.value.former_district === 'string' ? attrs.value.former_district : '')
  if (legacy) return slugifyLocality(legacy)
  return areaKey.value
})

const supportHotline = PROVINCE_EMERGENCY_HOTLINES.find(h => h.id === 'rescue-tourism') || PROVINCE_EMERGENCY_HOTLINES[0] || {
  name: `Cứu hộ Du lịch ${PROVINCE_CONFIG.identity.brandDisplayName}`,
  phone: '114',
  tel_uri: 'tel:114',
}
const supportHotlineTel = supportHotline.tel_uri.replace(/^tel:/, '')
const fallbackPolicePhone = PROVINCE_EMERGENCY_HOTLINES.find(h => h.id === 'rescue-police')?.phone || '113'

const policePhone = computed(() => {
  return attrs.value.police_phone || fallbackPolicePhone
})

const healthPhone = computed(() => {
  return attrs.value.health_phone ? String(attrs.value.health_phone) : ''
})

const accent = computed<'leaf' | 'clay' | 'amber' | 'river' | 'neutral'>(() => {
  const loc = localityKey.value
  const area = areaKey.value
  if (loc === 'long-ho') return 'leaf'
  if (loc === 'mang-thit' || loc === 'vung-liem') return 'clay'
  if (loc === 'binh-minh' || loc === 'binh-tan') return 'amber'
  if (loc === 'tra-on' || area === 'vinh-long') return 'river'
  return 'leaf'
})

interface TerroirSpec {
  title: string
  desc: string
  badge?: string
  season?: string
}

const terroirSpecs = computed<TerroirSpec[]>(() => {
  const name = props.place?.name || ''
  const loc = localityKey.value
  const area = areaKey.value

  if (name.includes('Lục Sĩ Thành') || name.includes('Phú Thành') || loc === 'tra-on') {
    return [
      {
        title: 'Bánh tráng nem Cù lao Mây',
        desc: 'Bánh tráng ngọt bùi, bánh tráng nem và bánh tráng ớt cay nồng tráng thủ công theo nếp nghề lâu đời trên cù lao ven sông Hậu.',
        badge: 'OCOP 4 sao',
        season: 'Quanh năm (rộ dịp Tết)',
      },
      {
        title: 'Cam sành Trà Ôn',
        desc: 'Cam sành trồng ven sông Măng Thít và vùng Trà Ôn cũ, tép mọng nước ngọt thanh.',
        badge: 'OCOP',
        season: 'Tháng 10 – Giêng âm lịch',
      },
      {
        title: 'Dưa lưới và chuối xiêm hữu cơ',
        desc: 'Đặc sản trái cây vườn cồn chín ngọt quanh năm.',
        badge: 'Đặc sản',
      },
    ]
  }

  if (name.includes('Mỹ Hòa') || name.includes('Cái Vồn') || loc === 'binh-minh') {
    return [
      {
        title: 'Bưởi Năm Roi Hoàng Gia',
        desc: 'Tép vàng tươi, ráo nước không hạt, vị chua ngọt trồng tại vùng chuyên canh sông Hậu.',
        badge: 'Chỉ dẫn PGI',
        season: 'Rộ tháng 8 – Chạp (Tết)',
      },
      {
        title: 'Tàu hũ ky làng nghề Mỹ Hòa',
        desc: 'Làng nghề hàng trăm năm lửa đỏ, làm từ hạt đậu nành nguyên chất thơm bùi giòn tan.',
        badge: 'Di sản Quốc gia',
      },
      {
        title: 'Rau xà lách xoong Thuận An',
        desc: 'Rau trồng theo dòng nước ngọt tự nhiên, lá dày xanh tốt, vị giòn ngọt đặc trưng.',
        badge: 'OCOP',
      },
    ]
  }

  if (
    name.includes('An Bình') ||
    name.includes('Bình Hòa Phước') ||
    name.includes('Đồng Phú') ||
    name.includes('Hòa Ninh') ||
    loc === 'long-ho'
  ) {
    return [
      {
        title: 'Chôm chôm Bình Hòa Phước',
        desc: 'Chôm chôm nhãn giòn ráo tróc cơm, chôm chôm Java chín đỏ vườn cây miệt cù lao An Bình.',
        badge: 'OCOP 4 sao',
        season: 'Rộ tháng 5 – 7 âm lịch',
      },
      {
        title: 'Nhãn xuồng cơm vàng Cù lao',
        desc: 'Cơm dày khô ráo, vị ngọt thanh sâu, thơm mùi hoa nhãn ven sông Cổ Chiên.',
        badge: 'Đặc sản',
      },
      {
        title: 'Sầu riêng Ri6 và mật ong hoa nhãn',
        desc: 'Thương hiệu sầu riêng Vĩnh Long cùng mật ong hoa nhãn nguyên chất tại các vườn homestay.',
        badge: 'OCOP',
      },
    ]
  }

  if (loc === 'mang-thit') {
    return [
      {
        title: 'Gốm đỏ Di sản Đương đại',
        desc: 'Làng nghề nung gạch gốm từ đất sét đỏ truyền thống hơn trăm năm dọc kênh Thầy Cai.',
        badge: 'Di sản',
        season: 'Quanh năm bên dòng Thầy Cai',
      },
      {
        title: 'Bưởi da xanh ruột hồng',
        desc: 'Trái da xanh ruột hồng mọng nước, vị ngọt thanh mát đạt tiêu chuẩn nông nghiệp sạch.',
        badge: 'OCOP',
      },
      {
        title: 'Nấm rơm và nông sản hữu cơ',
        desc: 'Mô hình ủ rơm truyền thống mang lại sản phẩm sạch, thơm ngon cho bữa cơm gia đình.',
        badge: 'OCOP',
      },
    ]
  }

  if (loc === 'binh-tan') {
    return [
      {
        title: 'Khoai lang tím Nhật Bình Tân',
        desc: 'Củ khoai ruột tím thẫm giàu tinh bột, xuất khẩu nhiều thị trường và được bảo hộ chỉ dẫn địa lý.',
        badge: 'Chỉ dẫn PGI',
        season: 'Thu hoạch tháng 11 – 3',
      },
      {
        title: 'Hành lá và rau màu chuyên canh',
        desc: 'Vựa rau màu lớn nhất tỉnh cung ứng hành lá, ớt, đậu tươi mới mỗi sớm mai cho cả vùng.',
        badge: 'OCOP',
      },
      {
        title: 'Dưa hấu và nông sản Bình Tân',
        desc: 'Dưa hấu vỏ mỏng ruột đỏ mọng nước cùng rau màu chuyên canh ven sông Hậu.',
        badge: 'Đặc sản',
      },
    ]
  }

  if (loc === 'tam-binh') {
    return [
      {
        title: 'Cam sành Tam Bình ruột vàng',
        desc: 'Trái to vỏ sần mọng nước, tép cam vàng tươi ngọt dịu được ưa chuộng khắp các tỉnh phía Nam.',
        badge: 'OCOP 4 sao',
      },
      {
        title: 'Lúa thảo dược tím Ba Loan',
        desc: 'Hạt gạo giàu vi lượng dinh dưỡng canh tác tự nhiên trên đồng ruộng địa phương.',
        badge: 'OCOP',
      },
      {
        title: 'Nấm mối thiên nhiên đầu mùa',
        desc: 'Nấm mối tự nhiên chỉ xuất hiện vào đầu mùa mưa tại các vườn cam lâu năm đất cát mịn.',
        badge: 'Đặc sản quý',
      },
    ]
  }

  if (loc === 'vung-liem') {
    return [
      {
        title: 'Xoài cát núm Trung Thành',
        desc: 'Thịt chắc mịn, vị ngọt đậm đạt chứng nhận OCOP tiêu biểu địa phương.',
        badge: 'OCOP',
      },
      {
        title: 'Bánh tráng dừa nướng Trung Ngãi',
        desc: 'Bánh tráng béo vị nước cốt dừa nướng trên bếp than hồng giòn xốp dậy mùi thơm.',
        badge: 'Đặc sản',
      },
      {
        title: 'Làng dệt chiếu Cù lao Dài',
        desc: 'Làng nghề dệt chiếu cói dẻo dai in hoa nhiều màu gắn với đời sống thủ công vùng Vũng Liêm.',
        badge: 'Làng nghề',
      },
    ]
  }

  const anchors = Array.isArray(attrs.value.terroir_anchors)
    ? attrs.value.terroir_anchors.filter((a: unknown) => typeof a === 'string' && a.trim())
    : []
  if (anchors.length) {
    const former = attrs.value.former_district ? ` (${attrs.value.former_district})` : ''
    return anchors.slice(0, 3).map((title: string, idx: number) => ({
      title,
      desc: idx === 0
        ? `Nét văn hóa và đặc sản tiêu biểu của ${placeName.value}${former}.`
        : idx === 1
          ? `Nghề truyền thống và món ăn đặc trưng của người dân ${placeName.value}.`
          : `Điểm sinh thái, văn hóa và trải nghiệm nổi bật tại ${placeName.value}.`,
      badge: idx === 0 ? 'Địa phương' : idx === 1 ? 'Đặc sản' : 'Tiêu biểu',
    }))
  }

  if (area === 'ben-tre') {
    return [
      {
        title: 'Kẹo dừa và sản phẩm từ dừa',
        desc: 'Đặc sản truyền thống chế biến từ nước cốt dừa tươi vùng Bến Tre cũ, đóng gói tiện mang làm quà.',
        badge: 'OCOP',
      },
      {
        title: 'Bưởi da xanh và trái cây miệt vườn',
        desc: 'Vườn cây ăn trái quanh năm dọc sông Tiền và sông Hàm Luông với bưởi da xanh, chôm chôm, sầu riêng.',
        badge: 'Chỉ dẫn PGI',
      },
      {
        title: 'Bánh tráng Mỹ Lồng và bánh phồng Sơn Đốc',
        desc: 'Hai làng nghề bánh truyền thống hơn trăm năm tuổi nổi tiếng khắp vùng sông nước.',
        badge: 'Di sản Quốc gia',
      },
    ]
  }

  if (area === 'tra-vinh') {
    return [
      {
        title: 'Dừa sáp Cầu Kè',
        desc: 'Giống dừa đặc sản cơm dày dẻo béo hiếm có, chế biến sinh tố, kem và mứt dừa sáp.',
        badge: 'Chỉ dẫn PGI',
      },
      {
        title: 'Bánh tét Trà Cuôn và bún nước lèo',
        desc: 'Ẩm thực kết hợp Kinh – Khmer – Hoa đặc trưng của khu vực Trà Vinh cũ.',
        badge: 'Đặc sản',
      },
      {
        title: 'Cốm dẹp và nông sản vùng giồng cát',
        desc: 'Sản phẩm gắn với lễ hội Ok Om Bok cùng đậu phộng, quýt đường và thủy sản ven biển.',
        badge: 'OCOP',
      },
    ]
  }

  return [
    {
      title: 'Bánh tét 3 màu nghệ nhân',
      desc: 'Nếp dẻo thơm quyện lá cẩm tím, lá dứa xanh và nhân đậu xanh thịt mỡ béo vừa.',
      badge: 'OCOP',
    },
    {
      title: 'Kẹo thèo lèo truyền thống',
      desc: 'Kẹo đậu phộng giòn tan bọc mè rang bùi béo, món quà quê ký ức phố thị Vĩnh Long.',
      badge: 'Đặc sản',
    },
    {
      title: 'Cá tai tượng chiên xù miệt vườn',
      desc: 'Vảy cá giòn tan cuốn bánh tráng rau rừng chấm nước mắm me quen thuộc ở vùng sông nước.',
      badge: 'Ẩm thực',
    },
  ]
})

interface TransitGuide {
  kicker: string
  detail: string
  vehicle: string
  tide: string
}

const transitGuide = computed<TransitGuide>(() => {
  const name = props.place?.name || ''
  const loc = localityKey.value
  const area = areaKey.value

  const isIsland =
    name.includes('An Bình') ||
    name.includes('Bình Hòa Phước') ||
    name.includes('Đồng Phú') ||
    name.includes('Hòa Ninh') ||
    name.includes('Lục Sĩ Thành') ||
    name.includes('Phú Thành') ||
    name.includes('Quới Thiện') ||
    name.includes('Thanh Bình')

  if (isIsland) {
    return {
      kicker: 'Sông nước và cù lao',
      detail:
        'Khu vực cù lao sông Cổ Chiên và sông Hậu: Cần qua phà An Bình (hoạt động 24/7), đò khách ven bến hoặc phà Đình Khao. Đường đan nông thôn 1.5–2.5m rợp bóng cây; thuận tiện nhất cho xe máy và xe đạp dạo vườn trái cây.',
      vehicle: 'Xe máy · Xe đạp · Đò máy',
      tide: 'Phà 24/7 · Nước lớn rằm',
    }
  }

  if (loc === 'mang-thit') {
    return {
      kicker: 'Dọc Kênh Thầy Cai',
      detail:
        'Tuyến ĐT 902 chạy dọc bờ kênh Thầy Cai ngắm nhìn hàng ngàn lò gạch gốm đỏ lâu đời. Đường nhựa thông thoáng thuận tiện cho ô tô 4–16 chỗ và xe máy. Có thể thuê tàu du lịch từ bến sông để ngắm khu lò gốm từ mặt nước.',
      vehicle: 'Ô tô · Xe máy · Thuyền vỏ lãi',
      tide: 'ĐT 902 cao ráo quanh năm',
    }
  }

  if (loc === 'binh-minh' || loc === 'binh-tan') {
    return {
      kicker: 'Cửa ngõ Cầu Cần Thơ và QL1A',
      detail:
        'Kết nối nhanh qua Quốc lộ 1A, Quốc lộ 54 và cầu Cần Thơ. Tuyến giao thông huyết mạch phẳng phiu, xe du lịch từ 4 đến 45 chỗ lưu thông thuận lợi đến tận các vùng trồng chuyên canh bưởi Năm Roi, khoai tím và làng nghề.',
      vehicle: 'Ô tô 4–45 chỗ · Xe máy đường dài',
      tide: 'Lưu thông thông suốt ngày đêm',
    }
  }

  if (loc === 'tam-binh' || loc === 'tra-on') {
    return {
      kicker: 'Vành đai Sông Măng Thít',
      detail:
        'Trục ĐT 904 và ĐT 905 kết nối các vựa cam sành và miệt vườn màu mỡ. Đường nông thôn mới rộng rãi, ô tô dưới 16 chỗ tiếp cận dễ dàng. Vào dịp triều cường ngày rằm và mùng một âm lịch, du khách nên chú ý quan sát mé đường ven rạch.',
      vehicle: 'Ô tô dưới 16 chỗ · Xe máy',
      tide: 'Triều cường nhẹ mé rạch ngày rằm',
    }
  }

  if (area === 'ben-tre') {
    return {
      kicker: 'Dải Cù Lao Xứ Dừa',
      detail:
        'Mạng lưới giao thông kết nối qua trục Quốc lộ 60, Quốc lộ 57B, Quốc lộ 57C và hệ thống cầu – bến đò vượt sông Tiền, Hàm Luông, Cổ Chiên. Thuận tiện di chuyển bằng ô tô, xe máy và thuyền du lịch sinh thái rạch dừa nước.',
      vehicle: 'Ô tô · Xe máy · Đò chèo rạch dừa',
      tide: 'Theo dõi con nước sông Hàm Luông',
    }
  }

  if (area === 'tra-vinh') {
    return {
      kicker: 'Hành Lang Cổ Chiên – Cung Hầu',
      detail:
        'Kết nối thông suốt qua Quốc lộ 53, Quốc lộ 54 và Quốc lộ 60 giữa hai nhánh sông Cổ Chiên – Cung Hầu hướng ra biển Đông. Đường rợp bóng cây cổ thụ trăm năm, thuận lợi cho cả ô tô đoàn và xe máy khám phá quần thể chùa Khmer.',
      vehicle: 'Ô tô · Xe máy · Xe đạp dưới tán cổ thụ',
      tide: 'Gió biển và thủy triều cửa sông',
    }
  }

  return {
    kicker: 'Trung tâm đô thị và kết nối',
    detail:
      'Hạ tầng đô thị hoàn chỉnh, đường nhựa rộng thoáng kết nối thẳng tới các điểm di tích, bến tàu du lịch và chợ trung tâm. Dễ dàng gọi taxi hoặc thuê xe máy tự lái để bắt đầu chuyến du ngoạn miệt vườn ven sông.',
    vehicle: 'Taxi · Xe máy · Xe buýt nội tỉnh',
    tide: 'Đường phố thông thoáng quanh năm',
  }
})
</script>

<style scoped>
.ward-terroir-digest {
  margin-block: var(--space-6);
  padding: var(--space-6) 0;
  background: transparent;
  border: 0;
  border-block: 1px solid var(--color-border);
  border-radius: 0;
  box-shadow: none;
  transition: border-color 0.2s ease;
}

.ward-terroir-digest:hover {
  border-color: var(--color-action-border);
}

.ward-terroir-digest__header {
  margin-block-end: var(--space-5);
}

.ward-terroir-digest__title {
  font-family: var(--font-editorial);
  font-size: clamp(1.25rem, 1.1rem + 0.5vw, 1.5rem);
  font-weight: 600;
  letter-spacing: var(--tracking-tight);
  color: var(--color-text);
  line-height: 1.3;
  text-wrap: balance;
  overflow-wrap: break-word;
  margin-block-end: var(--space-1);
}

.ward-terroir-digest__dek {
  font-size: 0.9375rem;
  color: var(--color-text-muted);
  line-height: 1.5;
  text-wrap: pretty;
  overflow-wrap: break-word;
  margin: 0;
}

.ward-terroir-digest__grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 0;
  border-block-start: 1px solid var(--color-border);
}

@media (min-width: 840px) {
  .ward-terroir-digest__grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

.ward-terroir-digest__card {
  display: flex;
  flex-direction: column;
  padding: var(--space-4) 0;
  background: transparent;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
}

@media (min-width: 840px) {
  .ward-terroir-digest__card {
    padding: var(--space-4) var(--space-4) var(--space-2);
    border-block-end: 0;
    border-inline-start: 1px solid var(--color-border);
  }
  .ward-terroir-digest__card:first-child {
    padding-inline-start: 0;
    border-inline-start: 0;
  }
  .ward-terroir-digest__card:last-child {
    padding-inline-end: 0;
  }
}

.ward-terroir-digest__card-head {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  margin-block-end: var(--space-3);
  padding-block-end: var(--space-2);
  border-bottom: 1px solid var(--color-border);
}

.ward-terroir-digest__card-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  inline-size: 2.25rem;
  block-size: 2.25rem;
  border-radius: var(--radius-control);
  background: var(--color-action-surface);
  color: var(--color-action);
  flex-shrink: 0;
  font-size: 1.125rem;
}

.ward-terroir-digest__head-text {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.ward-terroir-digest__kicker {
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--color-text-muted);
}

.ward-terroir-digest__card-title {
  font-family: var(--font-editorial);
  font-size: 1.05rem;
  font-weight: 600;
  color: var(--color-text);
  line-height: 1.3;
  text-wrap: balance;
  overflow-wrap: break-word;
  margin: 0;
}

/* OCOP Spec List */
.ward-terroir-digest__spec-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  flex-grow: 1;
}

.ward-terroir-digest__spec-item {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.ward-terroir-digest__spec-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
}

.ward-terroir-digest__spec-name {
  font-family: var(--font-editorial);
  font-size: 0.9375rem;
  font-weight: 600;
  line-height: 1.35;
  overflow-wrap: break-word;
  color: var(--color-text);
}

.ward-terroir-digest__tag {
  display: inline-flex;
  align-items: center;
  font-size: 0.6875rem;
  font-weight: 600;
  line-height: 1.35;
  padding: 0.125rem var(--space-2);
  border-radius: var(--radius-pill, 999px);
  background: var(--color-action-surface);
  color: var(--color-action);
  white-space: nowrap;
}

.ward-terroir-digest__spec-desc {
  font-size: 0.8125rem;
  color: var(--color-text-muted);
  line-height: 1.45;
  text-wrap: pretty;
  overflow-wrap: break-word;
  margin: 0;
}

/* Transit */
.ward-terroir-digest__transit-body {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  flex-grow: 1;
  justify-content: space-between;
}

.ward-terroir-digest__transit-text {
  font-size: 0.875rem;
  color: var(--color-text);
  line-height: 1.5;
  margin: 0;
}

.ward-terroir-digest__transit-pills {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.ward-terroir-digest__pill {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-size: 0.78125rem;
  font-weight: 500;
  color: var(--color-text-muted);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-control);
}

/* Contacts */
.ward-terroir-digest__contacts {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  flex-grow: 1;
  justify-content: space-between;
}

.ward-terroir-digest__contact-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  padding-block: var(--space-1);
}

.ward-terroir-digest__contact-meta {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.ward-terroir-digest__contact-label {
  font-size: 0.84375rem;
  font-weight: 600;
  color: var(--color-text);
}

.ward-terroir-digest__contact-sub {
  font-size: 0.71875rem;
  color: var(--color-text-muted);
}

.ward-terroir-digest__meta-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-block-end: var(--space-2);
}

.ward-terroir-digest__stamp {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-pill, 999px);
  font-size: 0.6875rem;
  font-weight: 600;
  line-height: 1.35;
  letter-spacing: var(--tracking-caps);
  text-transform: uppercase;
  background: color-mix(in srgb, var(--color-material-clay) 12%, transparent);
  color: var(--color-material-clay);
  border: 1px solid color-mix(in srgb, var(--color-material-clay) 24%, transparent);
}

.ward-terroir-digest__spec-badges {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  flex-wrap: wrap;
}

.ward-terroir-digest__season-tag {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.6875rem;
  font-weight: 500;
  line-height: 1.35;
  color: var(--color-material-amber);
  background: color-mix(in srgb, var(--color-material-amber) 10%, transparent);
  border: 1px solid color-mix(in srgb, var(--color-material-amber) 25%, transparent);
  border-radius: var(--radius-pill, 999px);
  padding: 0.125rem var(--space-2);
}

.ward-terroir-digest__call-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-1);
  font-size: 0.8125rem;
  font-weight: 600;
  min-height: 44px;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-pill, 999px);
  background: var(--color-action-surface);
  color: var(--color-action);
  border: 1px solid var(--color-action-border);
  text-decoration: none;
  white-space: nowrap;
  transition: background-color 0.2s cubic-bezier(0.16, 1, 0.3, 1), color 0.2s cubic-bezier(0.16, 1, 0.3, 1), transform 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}

@media (max-width: 640px) {
  .ward-terroir-digest__call-btn {
    min-height: 48px;
    padding: var(--space-2) var(--space-4);
  }
}

.ward-terroir-digest__call-btn:hover {
  background: var(--color-action);
  color: var(--color-on-action);
}

.ward-terroir-digest__call-btn:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.ward-terroir-digest__call-btn--urgent {
  background: var(--color-error);
  color: var(--color-on-action);
  border-color: var(--color-error);
}

.ward-terroir-digest__call-btn--urgent:hover {
  opacity: 0.9;
}

@media (prefers-reduced-motion: reduce) {
  .ward-terroir-digest,
  .ward-terroir-digest__call-btn {
    transition: none;
  }
}
</style>
