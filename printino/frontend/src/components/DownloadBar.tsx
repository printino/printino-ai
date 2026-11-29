import { Download, PencilLine, RotateCcw } from 'lucide-react'
import type { ReactNode } from 'react'
import type { ValidationStatus } from '../api/types'
import { VERDICT } from '../state/board'
import './DownloadBar.css'

interface Props {
  phase: 'talking' | 'running' | 'finished'
  result: ValidationStatus | null
  href: string | null
  warnings: string[]
  errors: string[]
  runError: string | null
  onRetry: () => void
  onChangePart: () => void
  onDownload: () => void
}

const PRINT_NOTE = 'No printer? The Printino team can print it and send it to you.'

/** The outcome: the verdict in display type, its one reason, and the one next action. */
export function DownloadBar({
  phase,
  result,
  href,
  warnings,
  errors,
  runError,
  onRetry,
  onChangePart,
  onDownload,
}: Props) {
  if (runError || result === 'failed' || result === 'failed_exception') {
    return (
      <Outcome tone="bad" verdict={VERDICT.failed} reason={runError ?? errors[0]}>
        <button type="button" className="btn btn--alert" onClick={onRetry}>
          <RotateCcw size={16} aria-hidden="true" /> Try again
        </button>
        <button type="button" className="btn btn--ghost" onClick={onChangePart}>
          <PencilLine size={16} aria-hidden="true" /> Change the part
        </button>
      </Outcome>
    )
  }

  if (result === 'not_printable') {
    return (
      <Outcome tone="bad" verdict={VERDICT.not_printable} reason={errors[0]}>
        <button type="button" className="btn btn--alert" onClick={onChangePart}>
          <PencilLine size={16} aria-hidden="true" /> Change the part
        </button>
      </Outcome>
    )
  }

  if (href && (result === 'printable' || result === 'review_required')) {
    return (
      <Outcome
        tone={result === 'printable' ? 'ok' : 'warn'}
        verdict={VERDICT[result]}
        reason={result === 'review_required' ? warnings[0] : 'Passed every print check.'}
      >
        <a className="btn btn--alert" href={href} download onClick={onDownload}>
          <Download size={16} aria-hidden="true" /> Download STL
        </a>
        <p className="dl__note">{PRINT_NOTE}</p>
      </Outcome>
    )
  }

  return (
    <Outcome tone="idle" verdict={phase === 'running' ? 'Making…' : null}>
      <button type="button" className="btn" disabled>
        <Download size={16} aria-hidden="true" /> Download STL
      </button>
      <p className="dl__note">
        {phase === 'running'
          ? 'Unlocks when the part passes the print checks.'
          : 'Describe a part and confirm it to get a print-ready file.'}
      </p>
    </Outcome>
  )
}

function Outcome({
  tone,
  verdict,
  reason,
  children,
}: {
  tone: 'ok' | 'warn' | 'bad' | 'idle'
  verdict: string | null
  reason?: string
  children: ReactNode
}) {
  return (
    <footer className="dl" aria-label="Result">
      {verdict && (
        <div className="dl__outcome" role={tone === 'bad' ? 'alert' : 'status'}>
          <p className={`dl__verdict dl__verdict--${tone}`}>{verdict}</p>
          {reason && <p className="dl__reason">{reason}</p>}
        </div>
      )}
      <div className="dl__actions">{children}</div>
    </footer>
  )
}
