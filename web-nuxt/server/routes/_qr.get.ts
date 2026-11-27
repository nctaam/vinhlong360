import { createError, defineEventHandler, getQuery, setHeader } from 'h3'
import { renderQrSvg } from '../utils/qrSvg'

export default defineEventHandler((event) => {
  const q = getQuery(event)
  const raw = Array.isArray(q.text) ? q.text[0] : q.text
  const text = typeof raw === 'string' ? raw.trim() : ''
  if (!text || text.length > 350) {
    throw createError({ statusCode: 400, statusMessage: 'Missing or invalid QR text parameter' })
  }
  const svg = renderQrSvg(text)
  setHeader(event, 'Content-Type', 'image/svg+xml; charset=utf-8')
  setHeader(event, 'Cache-Control', 'public, max-age=3600')
  return svg
})
