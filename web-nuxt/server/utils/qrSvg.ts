// Pure ISO/IEC 18004 Byte-mode QR Code encoder (Versions 1-10, ECC Level L) -> compact monochrome SVG.

const CAPACITY_L = [0, 17, 32, 53, 78, 106, 134, 154, 192, 230, 271]
const TOTAL_CODEWORDS = [0, 26, 44, 70, 100, 134, 172, 196, 242, 292, 346]
// [numBlocksGroup1, dataCodewordsGroup1, numBlocksGroup2, dataCodewordsGroup2, ecCodewordsPerBlock]
const EC_INFO: Array<[number, number, number, number, number]> = [
  [0, 0, 0, 0, 0],
  [1, 19, 0, 0, 7],
  [1, 34, 0, 0, 10],
  [1, 55, 0, 0, 15],
  [1, 80, 0, 0, 20],
  [1, 108, 0, 0, 26],
  [2, 68, 0, 0, 18],
  [2, 78, 0, 0, 20],
  [2, 97, 0, 0, 24],
  [2, 116, 0, 0, 30],
  [2, 68, 2, 69, 18],
]
const ALIGN_POS: number[][] = [[], [], [6, 18], [6, 22], [6, 26], [6, 30], [6, 34], [6, 22, 38], [6, 24, 42], [6, 26, 46], [6, 28, 50]]

const GF_EXP = new Uint8Array(512)
const GF_LOG = new Uint8Array(256)
for (let i = 0, x = 1; i < 255; i++) {
  GF_EXP[i] = x
  GF_LOG[x] = i
  x = x & 0x80 ? (x << 1) ^ 0x11d : x << 1
}
for (let i = 255; i < 512; i++) GF_EXP[i] = GF_EXP[i - 255]!

function gfMul(a: number, b: number): number {
  return a === 0 || b === 0 ? 0 : GF_EXP[GF_LOG[a]! + GF_LOG[b]!]!
}

function rsRemainder(data: number[], ecLen: number): number[] {
  let gen = [1]
  for (let i = 0; i < ecLen; i++) {
    const next = new Array(gen.length + 1).fill(0)
    const root = GF_EXP[i]!
    for (let j = 0; j < gen.length; j++) {
      next[j] ^= gen[j]!
      next[j + 1] ^= gfMul(gen[j]!, root)
    }
    gen = next
  }
  const res = new Array(ecLen).fill(0)
  for (const byte of data) {
    const factor = byte ^ res.shift()!
    res.push(0)
    for (let j = 0; j < ecLen; j++) res[j] ^= gfMul(gen[j + 1]!, factor)
  }
  return res
}

function encodeDataCodewords(bytes: Uint8Array, ver: number): number[] {
  const [, d1, n2, d2, ecLen] = EC_INFO[ver]!
  const n1 = EC_INFO[ver]![0]
  const totalData = n1 * d1 + n2 * d2
  const bits: number[] = []
  const pushBits = (val: number, len: number) => {
    for (let i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1)
  }
  pushBits(0b0100, 4) // Byte mode
  pushBits(bytes.length, ver >= 10 ? 16 : 8)
  for (const b of bytes) pushBits(b, 8)
  pushBits(0, Math.min(4, totalData * 8 - bits.length))
  while (bits.length % 8) bits.push(0)

  const cw: number[] = []
  for (let i = 0; i < bits.length; i += 8) {
    let v = 0
    for (let j = 0; j < 8; j++) v = (v << 1) | bits[i + j]!
    cw.push(v)
  }
  const pads = [0xec, 0x11]
  for (let i = 0; cw.length < totalData; i++) cw.push(pads[i % 2]!)

  const blocks: number[][] = []
  const ecs: number[][] = []
  let offset = 0
  for (let b = 0; b < n1 + n2; b++) {
    const len = b < n1 ? d1 : d2
    const slice = cw.slice(offset, offset + len)
    offset += len
    blocks.push(slice)
    ecs.push(rsRemainder(slice, ecLen))
  }

  const out: number[] = []
  const maxDataLen = Math.max(d1, d2)
  for (let i = 0; i < maxDataLen; i++) for (const bl of blocks) if (i < bl.length) out.push(bl[i]!)
  for (let i = 0; i < ecLen; i++) for (const ec of ecs) out.push(ec[i]!)
  return out
}

function bchFormatInfo(mask: number): number {
  const data = (0b01 << 3) | mask // ECC Level L = 01
  let d = data << 10
  while (31 - Math.clz32(d) >= 10) d ^= 0x537 << (31 - Math.clz32(d) - 10)
  return ((data << 10) | d) ^ 0x5412
}

function buildQrMatrix(text: string): number[][] {
  const bytes = new TextEncoder().encode(text)
  const ver = CAPACITY_L.findIndex((cap, v) => v >= 1 && cap >= bytes.length)
  if (ver < 1) throw new Error('QR payload too long (max 271 UTF-8 bytes)')

  const size = ver * 4 + 17
  const mat = Array.from({ length: size }, () => new Array<number>(size).fill(-1))
  const isFn = Array.from({ length: size }, () => new Array<boolean>(size).fill(false))

  const setFn = (r: number, c: number, dark: boolean) => {
    if (r < 0 || c < 0 || r >= size || c >= size) return
    mat[r]![c] = dark ? 1 : 0
    isFn[r]![c] = true
  }

  const drawFinder = (r0: number, c0: number) => {
    for (let r = -1; r <= 7; r++) {
      for (let c = -1; c <= 7; c++) {
        const outer = r === -1 || r === 7 || c === -1 || c === 7
        const ring = r === 0 || r === 6 || c === 0 || c === 6
        const core = r >= 2 && r <= 4 && c >= 2 && c <= 4
        setFn(r0 + r, c0 + c, !outer && (ring || core))
      }
    }
  }
  drawFinder(0, 0)
  drawFinder(0, size - 7)
  drawFinder(size - 7, 0)

  const centers = ALIGN_POS[ver]!
  for (const r of centers) {
    for (const c of centers) {
      if (isFn[r]![c]) continue
      for (let dr = -2; dr <= 2; dr++) {
        for (let dc = -2; dc <= 2; dc++) {
          setFn(r + dr, c + dc, Math.abs(dr) === 2 || Math.abs(dc) === 2 || (dr === 0 && dc === 0))
        }
      }
    }
  }

  for (let i = 8; i < size - 8; i++) {
    setFn(6, i, i % 2 === 0)
    setFn(i, 6, i % 2 === 0)
  }
  setFn(size - 8, 8, true)

  for (let i = 0; i < 9; i++) {
    if (i !== 6) {
      if (!isFn[8]![i]) setFn(8, i, false)
      if (!isFn[i]![8]) setFn(i, 8, false)
    }
  }
  for (let i = 0; i < 8; i++) {
    setFn(8, size - 1 - i, false)
    if (i < 7) setFn(size - 1 - i, 8, false)
  }

  if (ver >= 7) {
    let rem = ver << 12
    while (31 - Math.clz32(rem) >= 12) rem ^= 0x1f25 << (31 - Math.clz32(rem) - 12)
    const vBits = (ver << 12) | rem
    for (let i = 0; i < 18; i++) {
      const bit = ((vBits >>> i) & 1) === 1
      setFn(Math.floor(i / 3), size - 11 + (i % 3), bit)
      setFn(size - 11 + (i % 3), Math.floor(i / 3), bit)
    }
  }

  const codewords = encodeDataCodewords(bytes, ver)
  const totalBits = TOTAL_CODEWORDS[ver]! * 8
  const rawBits: number[] = []
  for (const cw of codewords) for (let b = 7; b >= 0; b--) rawBits.push((cw >>> b) & 1)
  while (rawBits.length < totalBits) rawBits.push(0)

  let bitIdx = 0
  let up = true
  for (let col = size - 1; col >= 1; col -= 2) {
    if (col === 6) col--
    for (let step = 0; step < size; step++) {
      const r = up ? size - 1 - step : step
      for (let dc = 0; dc < 2; dc++) {
        const c = col - dc
        if (!isFn[r]![c]) {
          mat[r]![c] = rawBits[bitIdx++] || 0
        }
      }
    }
    up = !up
  }

  const maskFn = 0 // Mask (r + c) % 2 === 0
  for (let r = 0; r < size; r++) {
    for (let c = 0; c < size; c++) {
      if (!isFn[r]![c] && (r + c) % 2 === 0) mat[r]![c] = (mat[r]![c] || 0) ^ 1
    }
  }

  const fmt = bchFormatInfo(maskFn)
  for (let i = 0; i < 15; i++) {
    const bit = ((fmt >>> i) & 1) === 1 ? 1 : 0
    if (i < 6) mat[8]![i] = bit
    else if (i < 8) mat[8]![i + 1] = bit
    else mat[8]![size - 15 + i] = bit

    if (i < 7) mat[size - 1 - i]![8] = bit
    else if (i < 9) mat[15 - i]![8] = bit
    else mat[14 - i]![8] = bit
  }

  return mat
}

export function renderQrSvg(text: string): string {
  const clean = text.trim()
  if (!clean || clean.length > 350) throw new Error('Invalid QR payload length')
  const mat = buildQrMatrix(clean)
  const n = mat.length
  const margin = 2
  const dim = n + margin * 2
  let paths = ''
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      if (mat[r]![c] === 1) paths += `M${c + margin},${r + margin}h1v1h-1z`
    }
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${dim} ${dim}" shape-rendering="crispEdges" role="img" aria-label="QR Code"><rect width="${dim}" height="${dim}" fill="#ffffff"/><path d="${paths}" fill="#111111"/></svg>`
}
