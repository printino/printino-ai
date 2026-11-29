// Mirrors printino.cad.spec (Pydantic) field for field. All lengths are millimetres.
// Kept honest by src/api/types.test.ts against printino/backend/tests/cadspec.schema.json.

export interface Dimensions {
  x: number | null
  y: number | null
  z: number | null
}

export interface HoleSpecification {
  diameter: number | null
  count: number | null
  positions: Record<string, number>[]
}

export interface CadSpec {
  object_type: string
  description: string
  dimensions: Dimensions
  wall_thickness: number | null
  holes: HoleSpecification[]
  tolerance: number | null
  additional_parameters: Record<string, string | number | boolean>
  assumptions: string[]
}

export const CADSPEC_FIELDS = [
  'object_type',
  'description',
  'dimensions',
  'wall_thickness',
  'holes',
  'tolerance',
  'additional_parameters',
  'assumptions',
] as const satisfies readonly (keyof CadSpec)[]

// printino.state.ValidationStatus
export type ValidationStatus =
  | 'pending'
  | 'generated'
  | 'failed'
  | 'printable'
  | 'review_required'
  | 'not_printable'
  | 'failed_exception'

export type RunStep = 'spec' | 'generate' | 'export' | 'validate' | 'repair' | 'finish'
export type EventStatus = 'running' | 'done' | 'failed' | 'repaired'

export interface RunEvent {
  seq: number
  step: RunStep
  status: EventStatus
  message: string
  attempt: number
  at: string
  result: ValidationStatus | null
  warnings: string[]
  errors: string[]
  /** On a repair: the CadSpec fields it changed, with their new values. */
  spec_patch: Partial<Record<keyof CadSpec, string | number | boolean>> | null
  /** On the final event: a plain-language follow-up the chat posts. */
  note: string | null
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface ChatTurnResponse {
  reply: string
  draft_spec: CadSpec | null
}

export interface PartSummary {
  id: string
  name: string
  size_label: string
  status: ValidationStatus
  created_at: string
  run_id: string | null
}

export type Scenario = 'repair' | 'printable' | 'review' | 'not_printable' | 'failed'
