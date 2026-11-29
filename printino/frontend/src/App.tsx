import { Menu } from 'lucide-react'
import { lazy, Suspense, useCallback, useEffect, useReducer, useState } from 'react'
import { ApiError, createRun, getParts, sendChat, stlUrl, subscribeRun } from './api/client'
import type { PartSummary, Scenario } from './api/types'
import { Chat, type PassProps } from './components/Chat'
import { DownloadBar } from './components/DownloadBar'
import { GateBoard } from './components/GateBoard'
import { PartsRail, type CurrentPart } from './components/PartsRail'
import type { StubTone } from './components/SpecPass'
import { capitalize, segmentKeyFor, sizeLabel, sizeWords } from './lib/formatSpec'
import { VERDICT } from './state/board'
import {
  DOWNLOADABLE,
  finalEvent,
  initialSession,
  madeSpec,
  phase as phaseOf,
  result as resultOf,
  sessionReducer,
  type Message,
  type SessionState,
} from './state/session'
import './App.css'

const PartPreview = lazy(() => import('./components/PartPreview'))

// Demo hook for the mocked backend: ?scenario=review | not_printable | failed | printable
const SCENARIO = new URLSearchParams(window.location.search).get('scenario') as Scenario | null

function currentPart(s: SessionState): CurrentPart | null {
  const spec = s.confirmed ?? s.draft
  if (!spec) return null
  const r = resultOf(s)
  return {
    name: capitalize(spec.object_type),
    sizeLabel: sizeLabel(spec) ?? 'Size chosen for you',
    status: r ?? (s.runError ? 'failed' : s.confirmed ? 'running' : 'draft'),
  }
}

/** The pass stub's live status: the same verdict words as the outcome block. */
function stubStatus(s: SessionState): { text: string; tone: StubTone } {
  const r = resultOf(s)
  if (s.runError || r === 'failed' || r === 'failed_exception')
    return { text: VERDICT.failed, tone: 'bad' }
  if (r === 'printable') return { text: VERDICT.printable, tone: 'ok' }
  if (r === 'review_required') return { text: VERDICT.review_required, tone: 'warn' }
  if (r === 'not_printable') return { text: VERDICT.not_printable, tone: 'bad' }
  return { text: 'Making…', tone: 'running' }
}

function errorText(err: unknown): string {
  return err instanceof ApiError ? err.message : 'Something went wrong. Try again.'
}

const prefersReducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

export default function App() {
  const [s, dispatch] = useReducer(sessionReducer, initialSession)
  const [parts, setParts] = useState<PartSummary[] | null>(null)
  const [railOpen, setRailOpen] = useState(false)
  const [focusSignal, setFocusSignal] = useState(0)

  const phase = phaseOf(s)
  const result = resultOf(s)
  const final = finalEvent(s)
  const made = madeSpec(s, segmentKeyFor)
  const downloadable = s.runId != null && result != null && DOWNLOADABLE.includes(result)

  const markSeen = useCallback(() => dispatch({ type: 'markSeen' }), [])

  useEffect(() => {
    getParts()
      .then(setParts)
      .catch(() => setParts([]))
  }, [])

  useEffect(() => {
    if (!s.runId) return
    // On a phone the board is below the chat: bring it into view when the run starts.
    if (window.matchMedia('(max-width: 767px)').matches) {
      document.querySelector('.work__board')?.scrollIntoView({
        behavior: prefersReducedMotion() ? 'auto' : 'smooth',
        block: 'start',
      })
    }
    return subscribeRun(s.runId, {
      onEvent: (event) => dispatch({ type: 'runEvent', event }),
      onEnd: () => {},
      onError: () =>
        dispatch({ type: 'runFailed', message: 'Lost the connection while making the part.' }),
    })
  }, [s.runId])

  const ask = useCallback(async (history: Pick<Message, 'role' | 'content'>[]) => {
    try {
      const response = await sendChat(history.map(({ role, content }) => ({ role, content })))
      dispatch({ type: 'reply', response })
    } catch (err) {
      dispatch({ type: 'chatFailed', message: errorText(err) })
    }
  }, [])

  const onSend = (text: string) => {
    markSeen()
    if (phase === 'finished') dispatch({ type: 'retry' })
    dispatch({ type: 'send', text })
    void ask([...s.messages, { role: 'user', content: text }])
  }

  const onRetryChat = () => {
    dispatch({ type: 'resend' })
    void ask(s.messages)
  }

  const makePart = async () => {
    if (!s.draft) return
    dispatch({ type: 'confirm' })
    try {
      const { run_id } = await createRun(s.draft, SCENARIO ?? undefined)
      dispatch({ type: 'runStarted', runId: run_id })
    } catch (err) {
      dispatch({ type: 'runFailed', message: errorText(err) })
    }
  }

  const retryRun = () => {
    dispatch({ type: 'retry' })
    void makePart()
  }

  const changePart = () => {
    markSeen()
    dispatch({ type: 'retry' })
    setFocusSignal((n) => n + 1)
  }

  const newPart = () => {
    dispatch({ type: 'reset' })
    setRailOpen(false)
    setFocusSignal((n) => n + 1)
  }

  const confirmedId =
    s.confirmed != null ? (s.messages.findLast((m) => m.spec === s.confirmed)?.id ?? null) : null
  const latestSpecId = s.messages.findLast((m) => m.spec)?.id ?? null

  const passFor = (m: Message): PassProps | null => {
    if (!m.spec) return null
    if (m.id === confirmedId && made) {
      const changed = Object.fromEntries(
        Object.entries(made.changedAt).map(([key, seq]) => [
          key,
          seq > s.seenSeq ? ('held' as const) : ('kept' as const),
        ]),
      )
      return { spec: made.spec, state: 'confirmed', status: stubStatus(s), changed }
    }
    if (m.id === latestSpecId && !s.confirmed) {
      return {
        spec: m.spec,
        state: 'draft',
        status: { text: 'Not started yet', tone: 'idle' },
        onConfirm: makePart,
      }
    }
    return { spec: m.spec, state: 'superseded', status: { text: 'Replaced', tone: 'idle' } }
  }

  const textFor = (m: Message): string => {
    if (m.id !== confirmedId) return m.content
    return phase === 'finished' ? "Here's what I made:" : 'Making this:'
  }

  return (
    <div className={`app${s.confirmed ? ' app--confirmed' : ''}`}>
      <header className="topbar on-slate">
        <button
          type="button"
          className="topbar__menu"
          aria-label="Your parts"
          aria-expanded={railOpen}
          aria-controls="parts-rail"
          onClick={() => setRailOpen(true)}
        >
          <Menu size={22} aria-hidden="true" />
        </button>
        <p className="topbar__brand">Printino</p>
      </header>

      <PartsRail
        id="parts-rail"
        open={railOpen}
        current={currentPart(s)}
        parts={parts}
        onNew={newPart}
        onClose={() => setRailOpen(false)}
      />
      {railOpen && (
        <button
          type="button"
          className="scrim"
          aria-label="Close parts"
          onClick={() => setRailOpen(false)}
        />
      )}

      <Chat
        messages={s.messages}
        sending={s.sending}
        error={s.chatError}
        locked={phase === 'running'}
        passFor={passFor}
        textFor={textFor}
        onSend={onSend}
        onRetry={onRetryChat}
        focusSignal={focusSignal}
      />

      <section
        className={`work on-slate${downloadable ? ' work--has-model' : ''}`}
        aria-label="Your part"
      >
        <div className="work__preview">
          {downloadable && s.runId ? (
            <Suspense fallback={<p className="work__empty">Loading the preview…</p>}>
              <PartPreview url={stlUrl(s.runId)} />
            </Suspense>
          ) : (
            <div className="work__empty" aria-hidden={!s.confirmed}>
              {s.confirmed && sizeWords(made?.spec ?? s.confirmed) && (
                <p className="work__size figure">{sizeWords(made?.spec ?? s.confirmed)}</p>
              )}
            </div>
          )}
        </div>

        <div className="work__board">
          <GateBoard
            events={s.events}
            seenSeq={s.seenSeq}
            started={s.confirmed != null}
            finished={phase === 'finished'}
            onSeen={markSeen}
          />
        </div>

        <DownloadBar
          phase={phase}
          result={result}
          href={downloadable && s.runId ? stlUrl(s.runId) : null}
          warnings={final?.warnings ?? []}
          errors={final?.errors ?? []}
          runError={s.runError}
          onRetry={retryRun}
          onChangePart={changePart}
          onDownload={markSeen}
        />
      </section>
    </div>
  )
}
