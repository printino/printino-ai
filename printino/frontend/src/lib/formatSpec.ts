import type { CadSpec } from '../api/types'

export interface SpecSegment {
  /** Stable id, also used to mark segments a repair changed. */
  key: string
  label: string
  value: string
  /** Measurements set in tabular mono; words stay in the body face. */
  measure: boolean
  wide?: boolean
}

export interface SpecView {
  title: string
  description: string
  segments: SpecSegment[]
  assumptions: string[]
}

const LENGTH_WORDS = ['diameter', 'width', 'length', 'thickness', 'height', 'depth', 'max_']
const ROUND_WORDS = /round|cylind|washer|spacer|ring|sleeve|bush|disc|coaster|tube|pipe/i

export function mm(value: number): string {
  return `${Number(value.toFixed(2))}`
}

export function capitalize(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1)
}

function isRound(spec: CadSpec): boolean {
  const { x, y } = spec.dimensions
  return x != null && x === y && ROUND_WORDS.test(`${spec.object_type} ${spec.description}`)
}

/** Compact size for tight places (parts rail): "Ø 18 × 12 mm" or "40 × 30 × 4 mm". */
export function sizeLabel(spec: CadSpec): string | null {
  const { x, y, z } = spec.dimensions
  if (isRound(spec)) return z != null ? `Ø ${mm(x!)} × ${mm(z)} mm` : `Ø ${mm(x!)} mm`
  const set = [x, y, z].filter((v): v is number => v != null)
  if (set.length === 0) return null
  return `${set.map(mm).join(' × ')} mm`
}

/** Size in words, so nobody has to guess which number is the height. */
export function sizeWords(spec: CadSpec): string | null {
  const { x, y, z } = spec.dimensions
  if (isRound(spec)) {
    return [`Ø ${mm(x!)} mm`, z != null ? `${mm(z)} mm tall` : null].filter(Boolean).join(' · ')
  }
  const parts = [
    x != null ? `${mm(x)} mm wide` : null,
    y != null ? `${mm(y)} mm deep` : null,
    z != null ? `${mm(z)} mm tall` : null,
  ].filter(Boolean)
  return parts.length ? parts.join(' · ') : null
}

function holeCount(spec: CadSpec): number {
  return spec.holes.reduce((n, h) => n + (h.count ?? 1), 0)
}

function holesLabel(spec: CadSpec): string {
  if (spec.holes.length === 0) return 'None'
  return spec.holes
    .map((h) => {
      const size = h.diameter != null ? `Ø ${mm(h.diameter)} mm` : 'size chosen for you'
      return h.count && h.count > 1 ? `${h.count} × ${size}` : size
    })
    .join(', ')
}

function humanizeKey(key: string): string {
  return capitalize(key.replace(/_deg$/, '').replace(/^max_/, 'max ').replaceAll('_', ' '))
}

function paramValue(key: string, value: string | number | boolean): string {
  if (typeof value === 'boolean') return value ? 'Yes' : 'No'
  if (typeof value === 'number') {
    if (key.endsWith('_deg')) return `${mm(value)}°`
    if (LENGTH_WORDS.some((w) => key.includes(w))) return `${mm(value)} mm`
    return mm(value)
  }
  return value
}

/** Which pass segment shows a given CadSpec field (for marking repair changes). */
export function segmentKeyFor(field: string): string {
  switch (field) {
    case 'dimensions':
      return 'size'
    case 'holes':
      return 'holes'
    case 'wall_thickness':
      return 'wall'
    case 'tolerance':
      return 'fit'
    default:
      return `param:${field}`
  }
}

/** Turns a CadSpec into plain-language segments. Field names never reach the user. */
export function formatSpec(spec: CadSpec): SpecView {
  const size = sizeWords(spec)
  const segments: SpecSegment[] = [
    { key: 'size', label: 'Size', value: size ?? 'Chosen for you', measure: size != null, wide: true },
    {
      key: 'holes',
      label: holeCount(spec) > 1 ? 'Holes' : 'Hole',
      value: holesLabel(spec),
      measure: spec.holes.length > 0,
    },
    {
      key: 'wall',
      label: 'Wall',
      value: spec.wall_thickness != null ? `${mm(spec.wall_thickness)} mm` : 'Chosen for you',
      measure: spec.wall_thickness != null,
    },
    {
      key: 'fit',
      label: 'Extra room',
      value: spec.tolerance != null ? `${mm(spec.tolerance)} mm` : 'Standard',
      measure: spec.tolerance != null,
    },
    ...Object.entries(spec.additional_parameters).map(([key, value]) => ({
      key: `param:${key}`,
      label: humanizeKey(key),
      value: paramValue(key, value),
      measure: typeof value === 'number',
    })),
  ]
  return {
    title: capitalize(spec.object_type),
    description: spec.description,
    segments,
    assumptions: spec.assumptions,
  }
}
