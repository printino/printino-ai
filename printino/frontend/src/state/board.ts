import type { RunEvent, RunStep, ValidationStatus } from '../api/types'

export type RowState =
  | 'waiting'
  | 'running'
  | 'done'
  | 'failed'
  | 'fixed'
  | 'skipped'
  | 'printable'
  | 'review_required'
  | 'not_printable'

export interface BoardRow {
  step: RunStep
  label: string
  state: RowState
  detail: string
  /** Time the step took ("2 s"), "…" while running, null before it ran. */
  took: string | null
  attempt: number
  /** Changed by a repair after the user last looked: holds the alert colour. */
  changed: boolean
  /** Seq of the last event that touched this row. */
  lastSeq: number | null
}

/** One verdict vocabulary for the board, the outcome block and the pass stub. */
export const VERDICT: Record<ValidationStatus, string> = {
  printable: 'Printable',
  review_required: 'Printable, with a note',
  not_printable: 'Not printable',
  failed: 'Failed',
  failed_exception: 'Failed',
  pending: 'Waiting',
  generated: 'Made',
}

export const STATE_TEXT: Record<RowState, string> = {
  waiting: 'Waiting',
  running: 'Running',
  done: 'Done',
  failed: 'Failed',
  fixed: 'Fixed',
  skipped: 'Skipped',
  printable: VERDICT.printable,
  review_required: VERDICT.review_required,
  not_printable: VERDICT.not_printable,
}

const LABELS: Record<RunStep, string> = {
  spec: 'You confirmed it',
  generate: 'Build the model',
  export: 'Make the STL file',
  validate: 'Print checks',
  repair: 'Repair',
  finish: 'Result',
}

const ORDER: RunStep[] = ['spec', 'generate', 'export', 'validate', 'repair', 'finish']
const DOWNLOADABLE: ValidationStatus[] = ['printable', 'review_required']

interface Working {
  state: RowState
  detail: string
  tookMs: number
  attempt: number
  changedSeq: number | null
  lastSeq: number | null
  /** The failure a repair fixed; kept so the row still tells it after passing. */
  failedNote: string | null
}

const blank = (): Working => ({
  state: 'waiting',
  detail: '',
  tookMs: 0,
  attempt: 0,
  changedSeq: null,
  lastSeq: null,
  failedNote: null,
})

function toResult(result: ValidationStatus): RowState {
  return result === 'printable' || result === 'review_required' || result === 'not_printable'
    ? result
    : 'failed'
}

function took(row: Working): string | null {
  if (row.state === 'running') return '…'
  if (row.lastSeq == null || row.state === 'skipped') return null
  return row.tookMs < 500 ? '<1 s' : `${Math.round(row.tookMs / 1000)} s`
}

/**
 * Folds the event stream into one row per step. Rows update in place and never reorder;
 * a repaired failure stays readable in the row's detail line.
 */
export function boardRows(events: RunEvent[], seenSeq: number): BoardRow[] {
  const rows = new Map<RunStep, Working>()
  for (const step of ORDER) if (step !== 'repair') rows.set(step, blank())

  let prevAt: number | null = null
  for (const e of events) {
    const at = Date.parse(e.at)
    const delta = prevAt == null ? 0 : at - prevAt
    prevAt = at

    if (e.step === 'finish') {
      const checks = rows.get('validate')!
      if (checks.state === 'running') checks.tookMs += delta
      const passed = e.result != null && DOWNLOADABLE.includes(e.result)
      if (checks.state !== 'waiting') {
        checks.state = passed ? 'done' : 'failed'
        checks.detail = passed
          ? checks.failedNote
            ? `${checks.failedNote} · passed after repair`
            : 'Passed'
          : 'Did not pass'
        checks.lastSeq = e.seq
      }
      if (!passed) {
        for (const row of rows.values()) if (row.state === 'waiting') row.state = 'skipped'
      }
      const finish = rows.get('finish')!
      finish.state = e.result ? toResult(e.result) : 'failed'
      finish.detail = ''
      finish.lastSeq = e.seq
      continue
    }

    const row = rows.get(e.step) ?? blank()
    rows.set(e.step, row)
    if (e.status !== 'running') row.tookMs += delta
    row.attempt = Math.max(row.attempt, e.attempt)
    row.lastSeq = e.seq
    // Only the repair itself is "the change"; re-runs that came out the same hold nothing.
    if (e.status === 'repaired') row.changedSeq = e.seq

    row.state = e.status === 'repaired' ? 'fixed' : e.status === 'failed' ? 'failed' : e.status
    if (e.step === 'validate' && e.status === 'failed') row.failedNote = e.message
    // A detail line only where it says something the label does not: the checks, the repair,
    // and failures. "Build the model / Model built" would only repeat itself.
    const informative = e.step === 'validate' || e.step === 'repair' || e.status === 'failed'
    row.detail = !informative
      ? ''
      : e.step === 'validate' && row.failedNote && e.status === 'running'
        ? `${row.failedNote} · checking again`
        : e.message
  }

  return ORDER.filter((step) => rows.has(step)).map((step) => {
    const row = rows.get(step)!
    return {
      step,
      label: LABELS[step],
      state: row.state,
      detail: row.detail,
      took: took(row),
      attempt: row.attempt,
      changed: row.changedSeq != null && row.changedSeq > seenSeq,
      lastSeq: row.lastSeq,
    }
  })
}
