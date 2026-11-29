import { describe, expect, it } from 'vitest'
import type { CadSpec } from '../api/types'
import { formatSpec, sizeLabel } from './formatSpec'

const base: CadSpec = {
  object_type: 'spacer',
  description: 'Round spacer',
  dimensions: { x: 18, y: 18, z: 12 },
  wall_thickness: null,
  holes: [{ diameter: 8.2, count: 1, positions: [] }],
  tolerance: 0.2,
  additional_parameters: {},
  assumptions: ['The hole is centred.'],
}

const value = (spec: CadSpec, label: string) =>
  formatSpec(spec).segments.find((s) => s.label === label)?.value

describe('formatSpec', () => {
  it('reads a spec back in plain language', () => {
    const view = formatSpec(base)
    expect(view.title).toBe('Spacer')
    expect(value(base, 'Size')).toBe('Ø 18 mm · 12 mm tall')
    expect(value(base, 'Hole')).toBe('Ø 8.2 mm')
    expect(value(base, 'Wall')).toBe('Chosen for you')
    expect(value(base, 'Extra room')).toBe('0.2 mm')
    expect(view.assumptions).toEqual(['The hole is centred.'])
  })

  it('never leaks field names', () => {
    const spec: CadSpec = {
      ...base,
      dimensions: { x: null, y: null, z: null },
      holes: [{ diameter: 4, count: 2, positions: [] }],
      additional_parameters: { cable_diameter: 6, support_angle_deg: 65, lid: true },
    }
    // Everything a user can read: segment keys are internal ids and never rendered.
    const view = formatSpec(spec)
    const text = JSON.stringify([
      view.title,
      view.description,
      view.assumptions,
      view.segments.map(({ label, value }) => [label, value]),
    ])
    expect(text).not.toMatch(/object_type|wall_thickness|additional_parameters|_deg|cable_/)
    expect(value(spec, 'Size')).toBe('Chosen for you')
    expect(value(spec, 'Holes')).toBe('2 × Ø 4 mm')
    expect(value(spec, 'Cable diameter')).toBe('6 mm')
    expect(value(spec, 'Support angle')).toBe('65°')
    expect(value(spec, 'Lid')).toBe('Yes')
  })

  it('names the axes for box parts and keeps the rail compact', () => {
    const box: CadSpec = { ...base, object_type: 'storage box', description: 'Box', holes: [],
      dimensions: { x: 80, y: 60, z: 40 } }
    expect(value(box, 'Size')).toBe('80 mm wide · 60 mm deep · 40 mm tall')
    expect(sizeLabel(box)).toBe('80 × 60 × 40 mm')
    expect(sizeLabel(base)).toBe('Ø 18 × 12 mm')
  })

  it('sets words in the body face and measurements in mono', () => {
    const seg = (key: string) => formatSpec(base).segments.find((s) => s.key === key)!
    expect(seg('wall').measure).toBe(false)
    expect(seg('size').measure).toBe(true)
  })

  it('returns null size when nothing is set', () => {
    expect(sizeLabel({ ...base, dimensions: { x: null, y: null, z: null } })).toBeNull()
  })
})
