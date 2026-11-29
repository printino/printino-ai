import { ChevronDown } from 'lucide-react'
import { useState } from 'react'
import type { CadSpec } from '../api/types'
import { formatSpec, sizeWords } from '../lib/formatSpec'
import './SpecPass.css'

export type PassState = 'draft' | 'superseded' | 'confirmed'
export type StubTone = 'idle' | 'running' | 'ok' | 'warn' | 'bad'

interface Props {
  spec: CadSpec
  state: PassState
  /** Live status in the stub; the same words the outcome block uses. */
  status: { text: string; tone: StubTone }
  /** Segment key -> 'held' (changed, not yet seen: yellow) or 'kept' (changed, seen). */
  changed?: Record<string, 'held' | 'kept'>
  onConfirm?: () => void
  onChange?: () => void
}

/** The collected spec, read back as a segmented pass. The user confirms it before anything runs. */
export function SpecPass({ spec, state, status, changed = {}, onConfirm, onChange }: Props) {
  const view = formatSpec(spec)
  // On phones a confirmed pass collapses to one line so the outcome stays in reach.
  const [open, setOpen] = useState(false)
  const collapsible = state === 'confirmed'

  return (
    <article
      className={`pass pass--${state}${collapsible && !open ? ' is-collapsed' : ''}`}
      aria-label={`${view.title} spec`}
    >
      <div className="pass__main">
        <header className="pass__head">
          <h3 className="pass__title">{view.title}</h3>
          <p className="pass__desc">{view.description}</p>
          <p className="pass__summary figure">{sizeWords(spec)}</p>
        </header>

        <div className="pass__body">
          <dl className="pass__segments">
            {view.segments.map((s) => (
              <div
                className={`pass__segment${s.wide ? ' is-wide' : ''}${changed[s.key] ? ` is-${changed[s.key]}` : ''}`}
                key={s.key}
              >
                <dt className="label">{s.label}</dt>
                <dd className={s.measure ? 'figure' : 'words'}>{s.value}</dd>
                {changed[s.key] && <dd className="pass__changed">Changed so it prints</dd>}
              </div>
            ))}
          </dl>

          {view.assumptions.length > 0 && (
            <div className="pass__assume">
              <p className="label">I assumed</p>
              <ul>
                {view.assumptions.map((a) => (
                  <li key={a}>{a}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      <div className={`pass__stub pass__stub--${status.tone}`}>
        <p className="pass__stub-value">{status.text}</p>
        {collapsible && (
          <button
            type="button"
            className="pass__toggle"
            aria-expanded={open}
            onClick={() => setOpen((v) => !v)}
          >
            {open ? 'Hide details' : 'Show details'}
            <ChevronDown size={16} aria-hidden="true" />
          </button>
        )}
      </div>

      {state === 'draft' && (
        <div className="pass__actions">
          <button type="button" className="btn btn--alert" onClick={onConfirm}>
            Make this part
          </button>
          <button type="button" className="btn btn--ghost" onClick={onChange}>
            Change something
          </button>
        </div>
      )}
      {state === 'superseded' && <p className="pass__note">Replaced by the version below.</p>}
    </article>
  )
}
