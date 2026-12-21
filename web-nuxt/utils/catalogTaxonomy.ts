/**
 * Normalized Vietnamese sub-category buckets (taxonomy) for catalog pagination.
 * Maps 100+ raw English / snake_case `sub_category` values from Postgres/SQLite
 * into 3-4 clear Vietnamese filter buckets per entity type so zero raw slugs appear in UI.
 */

export interface SubBucketDef {
  key: string
  label: string
  slugs: readonly string[]
}

export interface SubBucketOption extends SubBucketDef {
  count: number
}

export const CATALOG_SUB_BUCKETS: Record<string, readonly SubBucketDef[]> = {
  attraction: [
    {
      key: 'tam-linh',
      label: 'Chùa, đình và tâm linh',
      slugs: ['pagoda', 'church', 'spiritual-attraction', 'temple', 'shrine', 'cao-dai-temple'],
    },
    {
      key: 'miet-vuon',
      label: 'Miệt vườn và sinh thái',
      slugs: ['eco-tourism', 'garden', 'beach', 'waterway', 'island', 'lake', 'wind-farm', 'boat-tour'],
    },
    {
      key: 'van-hoa-lang-nghe',
      label: 'Di tích và làng nghề',
      slugs: ['cultural-experience', 'museum', 'heritage-house', 'cultural-village', 'monument', 'craft-workshop'],
    },
    {
      key: 'cho-diem-dung',
      label: 'Chợ và điểm dừng chân',
      slugs: ['market', 'bridge', 'tourist-spot', 'street-food-area', 'com_binh_dan'],
    },
  ],
  history: [
    {
      key: 'chua-dinh',
      label: 'Chùa cổ, đình và nhà thờ',
      slugs: ['pagoda', 'shrine', 'temple', 'church'],
    },
    {
      key: 'di-tich',
      label: 'Di tích và khu tưởng niệm',
      slugs: ['historic-site', 'historical-relic', 'memorial', 'archaeological-site', 'monument'],
    },
    {
      key: 'di-san-bao-tang',
      label: 'Di sản, bảo tàng và nhà cổ',
      slugs: ['cultural-heritage', 'communal-house', 'museum', 'heritage-house'],
    },
  ],
  nature: [
    {
      key: 'cu-lao-song',
      label: 'Cù lao, cồn và sông nước',
      slugs: ['island', 'river-island', 'waterway', 'sandbar'],
    },
    {
      key: 'rung-cay',
      label: 'Rừng ngập mặn và cây di sản',
      slugs: ['mangrove-forest', 'forest', 'heritage-tree'],
    },
    {
      key: 'bien-sinh-thai',
      label: 'Bãi biển, hồ và sinh thái',
      slugs: ['beach', 'lake', 'ecotourism', 'eco-tourism', 'fruit-garden', 'wind-farm'],
    },
  ],
  craft_village: [
    {
      key: 'gom-dat',
      label: 'Gốm đỏ và gạch ngói',
      slugs: ['pottery'],
    },
    {
      key: 'dan-det-moc',
      label: 'Đan lát, dệt và thủ công',
      slugs: ['basketry', 'weaving', 'woodcraft', 'ornamental-flowers'],
    },
    {
      key: 'che-bien-banh',
      label: 'Kẹo dừa, bánh và chế biến',
      slugs: ['confectionery', 'fruit-farming', 'food-processing', 'fermentation', 'noodle-soup', 'food'],
    },
    {
      key: 'nghe-truyen-thong',
      label: 'Nghề truyền thống khác',
      slugs: ['traditional-craft', 'craft-workshop'],
    },
  ],
  experience: [
    {
      key: 'sinh-thai-song-nuoc',
      label: 'Miệt vườn và sông nước',
      slugs: ['agri-tourism', 'eco-tour', 'farming', 'boat-tour', 'fishing'],
    },
    {
      key: 'van-hoa-bep-nghe',
      label: 'Văn hóa, bếp và làng nghề',
      slugs: ['cultural-experience', 'craft-workshop', 'cooking-class', 'performance', 'homestay-experience'],
    },
  ],
  accommodation: [
    {
      key: 'homestay',
      label: 'Homestay và nhà vườn',
      slugs: ['homestay', 'farmstay', 'ecolodge'],
    },
    {
      key: 'khach-san',
      label: 'Khách sạn',
      slugs: ['hotel'],
    },
    {
      key: 'resort',
      label: 'Resort và nghỉ dưỡng',
      slugs: ['resort'],
    },
    {
      key: 'nha-nghi',
      label: 'Nhà nghỉ và bungalow',
      slugs: ['nha-nghi', 'bungalow'],
    },
  ],
  restaurant: [
    {
      key: 'hai-san-song-nuoc',
      label: 'Hải sản và đặc sản sông',
      slugs: ['seafood_river', 'seafood'],
    },
    {
      key: 'bun-pho-com',
      label: 'Bún, phở, hủ tiếu và cơm',
      slugs: ['pho_bun', 'noodle-soup', 'com_binh_dan'],
    },
    {
      key: 'an-vat-quan-dia-phuong',
      label: 'Ăn vặt, bánh và quán quen',
      slugs: ['street_food', 'pastry', 'pancake', 'nhau', 'cafe_dessert'],
    },
    {
      key: 'chay-gia-dinh',
      label: 'Quán chay và nhà hàng',
      slugs: ['vegetarian_ethnic', 'chay', 'restaurant', 'cultural-experience'],
    },
  ],
  dish: [
    {
      key: 'bun-chao',
      label: 'Bún, hủ tiếu và cháo',
      slugs: ['noodle-soup', 'congee', 'beverage'],
    },
    {
      key: 'com-lau-nuong',
      label: 'Cơm, lẩu và món nướng',
      slugs: ['rice-dish', 'hotpot-grill', 'grilled', 'grilled-seafood', 'grilled-fish', 'nhau'],
    },
    {
      key: 'ca-hai-san',
      label: 'Cá đồng và hải sản',
      slugs: ['seafood', 'seafood_river', 'fish', 'shellfish', 'raw-seafood', 'insect-specialty', 'poultry', 'tofu', 'salad'],
    },
    {
      key: 'banh-che',
      label: 'Bánh dân gian và chè',
      slugs: ['pancake', 'dessert', 'pastry', 'confectionery', 'traditional-snack', 'traditional-pastry', 'traditional-dish', 'wrapped-roll', 'preserved-fruit'],
    },
  ],
  cafe: [
    {
      key: 'ca-phe-trang-mieng',
      label: 'Cà phê và tráng miệng',
      slugs: ['cafe_dessert', 'dessert'],
    },
    {
      key: 'ca-phe-khong-gian',
      label: 'Cà phê vỉa hè và không gian',
      slugs: ['street_food', 'cultural-experience'],
    },
  ],
  product: [
    {
      key: 'trai-cay-nong-san',
      label: 'Trái cây và nông sản',
      slugs: ['fruit', 'tuber', 'agricultural-product', 'tea', 'legume', 'ornamental-plant', 'fruit-farming'],
    },
    {
      key: 'dua-banh-mut',
      label: 'Sản phẩm dừa và bánh mứt',
      slugs: ['coconut-product', 'coconut-candy', 'traditional-pastry', 'rice-cracker'],
    },
    {
      key: 'kho-mam-thuc-pham',
      label: 'Thủy hải sản khô, mắm và thực phẩm',
      slugs: ['dried-seafood', 'seafood', 'freshwater-seafood', 'fish', 'fish-sauce', 'fermented-meat', 'fermented-food', 'processed-meat', 'charcuterie', 'seasoning', 'liquor', 'rice', 'rice-paper', 'processed-food', 'traditional-food'],
    },
    {
      key: 'dac-san-thu-cong',
      label: 'Đặc sản và thủ công',
      slugs: ['specialty', 'specialty-product', 'ocop-product', 'textile', 'handicraft'],
    },
  ],
  event: [
    {
      key: 'le-hoi-truyen-thong',
      label: 'Lễ hội và tưởng niệm',
      slugs: ['festival', 'cultural-event', 'memorial'],
    },
    {
      key: 'tet-hoi-thi',
      label: 'Tết, hội thi và mùa vụ',
      slugs: ['lunar-new-year', 'competition'],
    },
  ],
}

export function getSubBucketsForType(
  type: string,
  subCategoryCounts?: Record<string, number> | null,
): SubBucketOption[] {
  const defs = CATALOG_SUB_BUCKETS[type]
  if (!defs?.length) return []
  return defs
    .map((def) => {
      const count = subCategoryCounts
        ? def.slugs.reduce((sum, slug) => sum + Number(subCategoryCounts[slug] || 0), 0)
        : 0
      return { ...def, count }
    })
    .filter(opt => !subCategoryCounts || opt.count > 0)
}

export function resolveBucketSlugs(type: string, bucketKey: string): readonly string[] {
  if (!type || type === 'all' || !bucketKey || bucketKey === 'all') return []
  const found = (CATALOG_SUB_BUCKETS[type] || []).find(b => b.key === bucketKey)
  return found ? found.slugs : []
}
