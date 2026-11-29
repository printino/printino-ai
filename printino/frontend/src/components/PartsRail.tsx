import { Plus, X } from 'lucide-react'
import type { PartSummary, ValidationStatus } from '../api/types'
import './PartsRail.css'

export interface CurrentPart {
  name: string
  sizeLabel: string
  status: ValidationStatus | 'draft' | 'running'
}

interface Props {
  id: string
  open: boolean
  current: CurrentPart | null
  parts: PartSummary[] | null
  onNew: () => void
  onClose: () => void
}

const STATUS: Record<string, { text: string; tone: string }> = {
  draft: { text: 'Draft', tone: 'idle' },
  running: { text: 'Making', tone: 'running' },
  printable: { text: 'Printable', tone: 'ok' },
  review_required: { text: 'Needs a look', tone: 'warn' },
  not_printable: { text: 'Not printable', tone: 'bad' },
  failed: { text: 'Failed', tone: 'bad' },
  failed_exception: { text: 'Failed', tone: 'bad' },
}

function Status({ status }: { status: string }) {
  const s = STATUS[status] ?? { text: status, tone: 'idle' }
  return <span className={`rail__status rail__status--${s.tone} label`}>{s.text}</span>
}

export function PartsRail({ id, open, current, parts, onNew, onClose }: Props) {
  const empty = !current && (parts?.length ?? 0) === 0
  return (
    <aside id={id} className={`rail on-slate${open ? ' is-open' : ''}`} aria-label="Your parts">
      <div className="rail__top">
        <p className="rail__brand">Printino</p>
        <button type="button" className="rail__close" aria-label="Close parts" onClick={onClose}>
          <X size={20} aria-hidden="true" />
        </button>
      </div>

      <button type="button" className="btn btn--ghost rail__new" onClick={onNew}>
        <Plus size={18} aria-hidden="true" /> New part
      </button>

      <h2 className="rail__heading label">Your parts</h2>
      <ul className="rail__list">
        {current && (
          <li className="rail__item is-current" aria-current="true">
            <span className="rail__name" title={current.name}>
              {current.name}
            </span>
            <span className="rail__size figure">{current.sizeLabel}</span>
            <Status status={current.status} />
          </li>
        )}
        {parts?.map((p) => (
          <li key={p.id} className="rail__item">
            <span className="rail__name" title={p.name}>
              {p.name}
            </span>
            <span className="rail__size figure">{p.size_label}</span>
            <Status status={p.status} />
          </li>
        ))}
        {empty && <li className="rail__empty">Parts you make show up here.</li>}
      </ul>
    </aside>
  )
}
