import { useEffect, useMemo, useRef } from 'react'
import type { RunEvent } from '../api/types'
import { boardRows, STATE_TEXT, type BoardRow } from '../state/board'
import './GateBoard.css'

interface Props {
  events: RunEvent[]
  seenSeq: number
  started: boolean
  finished: boolean
  onSeen: () => void
}

const SEEN_AFTER_MS = 1500

/**
 * The run as a departure board: one row per pipeline step, updated in place.
 * A row a repair changed holds the alert colour until the finished board has actually been
 * in view for a moment (or the user does something next).
 */
export function GateBoard({ events, seenSeq, started, finished, onSeen }: Props) {
  const rows = useMemo(() => boardRows(events, seenSeq), [events, seenSeq])
  const latest = events.at(-1)
  const ref = useRef<HTMLElement>(null)
  const hasUnseen = rows.some((r) => r.changed)

  useEffect(() => {
    const el = ref.current
    if (!finished || !hasUnseen || !el) return
    let inView = false
    let timer: number | undefined
    const arm = () => {
      window.clearTimeout(timer)
      if (inView && document.visibilityState === 'visible') {
        timer = window.setTimeout(onSeen, SEEN_AFTER_MS)
      }
    }
    const io = new IntersectionObserver(
      ([entry]) => {
        inView = entry.intersectionRatio >= 0.6
        arm()
      },
      { threshold: [0, 0.6, 1] },
    )
    io.observe(el)
    document.addEventListener('visibilitychange', arm)
    return () => {
      io.disconnect()
      document.removeEventListener('visibilitychange', arm)
      window.clearTimeout(timer)
    }
  }, [finished, hasUnseen, onSeen])

  return (
    <section ref={ref} className={`board${started ? '' : ' board--queued'}`} aria-label="Progress">
      <div className="board__row board__row--head label" aria-hidden="true">
        <span>Took</span>
        <span>Step</span>
        <span>Status</span>
      </div>
      <ol>
        {rows.map((row) => (
          <Row key={row.step} row={row} justChanged={started && row.lastSeq === latest?.seq} />
        ))}
      </ol>
      {started && (
        <p className="visually-hidden" aria-live="polite">
          {latest ? latest.message : ''}
        </p>
      )}
    </section>
  )
}

const TONE: Record<BoardRow['state'], string> = {
  waiting: 'idle',
  skipped: 'idle',
  running: 'running',
  done: 'done',
  printable: 'ok',
  review_required: 'warn',
  failed: 'bad',
  not_printable: 'bad',
  fixed: 'done',
}

function Row({ row, justChanged }: { row: BoardRow; justChanged: boolean }) {
  return (
    <li
      className={`board__row board__row--${row.changed ? 'alert' : TONE[row.state]}${row.changed ? ' is-changed' : ''}`}
    >
      <span className="board__time figure">{row.took ?? ''}</span>
      <span className="board__step">
        <span className="board__label">
          {row.label}
          {row.step === 'repair' && <span className="board__again figure"> {row.attempt}/3</span>}
        </span>
        {row.detail && <span className="board__detail">{row.detail}</span>}
      </span>
      <span
        className={`board__status label${justChanged ? ' is-flipping' : ''}`}
        key={justChanged ? `${row.state}-${row.lastSeq}` : 'still'}
      >
        {row.state === 'running' && <span className="board__pulse" aria-hidden="true" />}
        {STATE_TEXT[row.state]}
      </span>
    </li>
  )
}
