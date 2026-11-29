import { describe, expect, it } from 'vitest'
import type { RunEvent } from '../api/types'
import { boardRows } from './board'

let seq = 0
const ev = (p: Partial<RunEvent> & Pick<RunEvent, 'step' | 'status'>): RunEvent => ({
  seq: seq++,
  message: p.step,
  attempt: 0,
  at: '2026-11-29T13:04:00Z',
  result: null,
  warnings: [],
  errors: [],
  spec_patch: null,
  note: null,
  ...p,
})

function repairRun(): RunEvent[] {
  seq = 0
  return [
    ev({ step: 'spec', status: 'done' }),
    ev({ step: 'generate', status: 'done' }),
    ev({ step: 'export', status: 'done' }),
    ev({ step: 'validate', status: 'failed', message: 'Wall too thin' }),
    ev({ step: 'repair', status: 'repaired', attempt: 1 }),
    ev({ step: 'export', status: 'done', attempt: 1 }),
    ev({ step: 'validate', status: 'running', attempt: 1 }),
    ev({ step: 'finish', status: 'done', result: 'printable' }),
  ]
}

describe('boardRows', () => {
  it('shows waiting rows before anything runs, without a repair row', () => {
    const rows = boardRows([], -1)
    expect(rows.map((r) => r.step)).toEqual(['spec', 'generate', 'export', 'validate', 'finish'])
    expect(rows.every((r) => r.state === 'waiting')).toBe(true)
  })

  it('updates rows in place and keeps their order', () => {
    const rows = boardRows(repairRun(), -1)
    expect(rows.map((r) => r.step)).toEqual([
      'spec',
      'generate',
      'export',
      'validate',
      'repair',
      'finish',
    ])
    expect(rows.find((r) => r.step === 'repair')?.state).toBe('fixed')
    const checks = rows.find((r) => r.step === 'validate')!
    expect(checks.state).toBe('done')
    // The failure the repair fixed stays readable after the checks pass.
    expect(checks.detail).toBe('Wall too thin · passed after repair')
    expect(rows.find((r) => r.step === 'finish')?.state).toBe('printable')
  })

  it('holds changed rows until they are seen', () => {
    const events = repairRun()
    const unseen = boardRows(events, -1)
      .filter((r) => r.changed)
      .map((r) => r.step)
    expect(unseen).toEqual(['repair'])
    expect(boardRows(events, events.at(-1)!.seq).some((r) => r.changed)).toBe(false)
  })

  it('marks checks failed when the part is not printable', () => {
    seq = 0
    const rows = boardRows(
      [
        ev({ step: 'validate', status: 'running' }),
        ev({ step: 'finish', status: 'failed', result: 'not_printable', errors: ['Too tall'] }),
      ],
      -1,
    )
    expect(rows.find((r) => r.step === 'validate')?.state).toBe('failed')
    // The reason is said once, in the outcome block; the Result row carries only the verdict.
    expect(rows.find((r) => r.step === 'finish')?.detail).toBe('')
  })

  it('never marks a plain failure as a change, and skips steps a failed run never reached', () => {
    seq = 0
    const rows = boardRows(
      [
        ev({ step: 'spec', status: 'done' }),
        ev({ step: 'generate', status: 'failed' }),
        ev({ step: 'finish', status: 'failed', result: 'failed' }),
      ],
      -1,
    )
    expect(rows.some((r) => r.changed)).toBe(false)
    expect(rows.find((r) => r.step === 'export')?.state).toBe('skipped')
    expect(rows.find((r) => r.step === 'validate')?.state).toBe('skipped')
  })

  it('reports how long each step took instead of a clock time', () => {
    seq = 0
    const rows = boardRows(
      [
        ev({ step: 'spec', status: 'done', at: '2026-11-29T13:00:00Z' }),
        ev({ step: 'generate', status: 'running', at: '2026-11-29T13:00:01Z' }),
        ev({ step: 'generate', status: 'done', at: '2026-11-29T13:00:04Z' }),
        ev({ step: 'export', status: 'running', at: '2026-11-29T13:00:05Z' }),
      ],
      -1,
    )
    expect(rows.find((r) => r.step === 'generate')?.took).toBe('3 s')
    expect(rows.find((r) => r.step === 'export')?.took).toBe('…')
    expect(rows.find((r) => r.step === 'validate')?.took).toBeNull()
  })
})
