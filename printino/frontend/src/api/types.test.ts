import { describe, expect, it } from 'vitest'
// Snapshot of printino.cad.spec.CadSpec.model_json_schema(), kept current by the backend tests.
import schema from '../../../backend/tests/cadspec.schema.json'
import { CADSPEC_FIELDS } from './types'

describe('CadSpec mirror', () => {
  it('has exactly the fields of the Pydantic model', () => {
    expect([...CADSPEC_FIELDS].sort()).toEqual(Object.keys(schema.properties).sort())
  })

  it('mirrors the nested models', () => {
    expect(Object.keys(schema.$defs.Dimensions.properties).sort()).toEqual(['x', 'y', 'z'])
    expect(Object.keys(schema.$defs.HoleSpecification.properties).sort()).toEqual([
      'count',
      'diameter',
      'positions',
    ])
  })
})
