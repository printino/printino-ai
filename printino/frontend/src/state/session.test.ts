import { describe, expect, it } from 'vitest'
import type { CadSpec, RunEvent } from '../api/types'
import {
  initialSession,
  madeSpec,
  phase,
  sessionReducer,
  type Action,
  type SessionState,
} from './session'

const spec: CadSpec = {
  object_type: 'washer',
  description: 'Washer',
  dimensions: { x: 20, y: 20, z: 2 },
  wall_thickness: null,
  holes: [],
  tolerance: null,
  additional_parameters: {},
  assumptions: [],
}

const finish: RunEvent = {
  seq: 0,
  step: 'finish',
  status: 'done',
  message: 'Ready',
  attempt: 0,
  at: '2026-11-29T13:00:00Z',
  result: 'printable',
  warnings: [],
  errors: [],
  spec_patch: null,
  note: 'Done. You can download it now.',
}

const run = (...actions: Action[]): SessionState => actions.reduce(sessionReducer, initialSession)

describe('sessionReducer', () => {
  it('talks, confirms, runs and finishes', () => {
    let s = run({ type: 'send', text: 'a washer' })
    expect(s.sending).toBe(true)
    s = sessionReducer(s, { type: 'reply', response: { reply: 'Check it', draft_spec: spec } })
    expect(s.draft).toBe(spec)
    expect(phase(s)).toBe('talking')

    s = sessionReducer(s, { type: 'confirm' })
    s = sessionReducer(s, { type: 'runStarted', runId: 'r1' })
    expect(phase(s)).toBe('running')

    s = sessionReducer(s, { type: 'runEvent', event: finish })
    s = sessionReducer(s, { type: 'runEvent', event: finish })
    expect(s.events).toHaveLength(1)
    expect(phase(s)).toBe('finished')
    // The chat speaks once when the run ends.
    expect(s.messages.filter((m) => m.content === finish.note)).toHaveLength(1)
  })

  it('applies repairs to what was made and remembers which segments changed', () => {
    const s = run(
      { type: 'reply', response: { reply: 'x', draft_spec: spec } },
      { type: 'confirm' },
      { type: 'runStarted', runId: 'r1' },
      { type: 'runEvent', event: { ...finish, seq: 3, step: 'repair', status: 'repaired',
        result: null, note: null, spec_patch: { wall_thickness: 1.2 } } },
    )
    const made = madeSpec(s, (f) => (f === 'wall_thickness' ? 'wall' : f))!
    expect(made.spec.wall_thickness).toBe(1.2)
    expect(made.changedAt).toEqual({ wall: 3 })
    expect(s.confirmed?.wall_thickness).toBeNull()
  })

  it('cannot confirm without a draft', () => {
    expect(run({ type: 'confirm' }).confirmed).toBeNull()
  })

  it('retry goes back to the draft so it can be changed', () => {
    const s = run(
      { type: 'reply', response: { reply: 'x', draft_spec: spec } },
      { type: 'confirm' },
      { type: 'runStarted', runId: 'r1' },
      { type: 'runFailed', message: 'boom' },
      { type: 'retry' },
    )
    expect(phase(s)).toBe('talking')
    expect(s.draft).toBe(spec)
    expect(s.runError).toBeNull()
  })

  it('keeps the chat error until a resend', () => {
    let s = run({ type: 'send', text: 'hi' }, { type: 'chatFailed', message: 'offline' })
    expect(s.chatError).toBe('offline')
    s = sessionReducer(s, { type: 'resend' })
    expect(s.chatError).toBeNull()
    expect(s.sending).toBe(true)
  })
})
