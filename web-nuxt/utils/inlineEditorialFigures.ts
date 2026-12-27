import type { ImageDescriptor } from '~/types/image'
import { sanitizeDisplayProse } from '~/composables/useEntityStory'

export interface InlineEditorialFigure {
  descriptor: ImageDescriptor
  galleryIndex: number
  sectionIndex: number
  disclosureId: string
  caption: string
}

export interface MapInlineEditorialFiguresOptions {
  skipCover?: boolean
}

/**
 * Maps gallery descriptors into structured, R20.10-compliant inline editorial
 * figures keyed by article section index. Preserves original gallery indices
 * so lightbox triggers open the exact matching media item.
 */
export function mapInlineEditorialFigures(
  descriptors: readonly ImageDescriptor[],
  sectionCount: number,
  entityIdToken: string,
  options?: MapInlineEditorialFiguresOptions,
): Map<number, InlineEditorialFigure[]> {
  const result = new Map<number, InlineEditorialFigure[]>()
  if (sectionCount <= 0 || !Array.isArray(descriptors) || descriptors.length === 0) {
    return result
  }

  const skipCover = options?.skipCover ?? true
  let inlineCount = 0

  for (let galleryIndex = 0; galleryIndex < descriptors.length; galleryIndex++) {
    if (skipCover && galleryIndex === 0) continue

    const descriptor = descriptors[galleryIndex]
    if (
      !descriptor?.url
      || descriptor.source_class === 'placeholder'
      || descriptor.source_class === 'user-uploaded'
    ) {
      continue
    }

    const sectionIndex = Math.min(inlineCount, sectionCount - 1)
    const disclosureId = `entity-image-disclosure-${entityIdToken}-inline-${galleryIndex}`
    const cleanedAlt = sanitizeDisplayProse(String(descriptor.alt || '').trim())
    const caption = cleanedAlt || 'Ảnh minh họa'

    const bucket = result.get(sectionIndex)
    const figure: InlineEditorialFigure = {
      descriptor,
      galleryIndex,
      sectionIndex,
      disclosureId,
      caption,
    }
    if (bucket) {
      bucket.push(figure)
    } else {
      result.set(sectionIndex, [figure])
    }

    inlineCount++
  }

  return result
}
