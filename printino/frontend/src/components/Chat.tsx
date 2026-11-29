import { ArrowUp, RotateCcw } from 'lucide-react'
import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from 'react'
import type { Message } from '../state/session'
import { SpecPass } from './SpecPass'
import './Chat.css'

const EXAMPLES = [
  'A spacer for a shelf, 18 mm wide, for an M8 bolt',
  'A washer for an M8 bolt',
  'A clip to hold a 6 mm cable to the wall',
]

export type PassProps = Omit<Parameters<typeof SpecPass>[0], 'onChange'>

interface Props {
  messages: Message[]
  sending: boolean
  error: string | null
  locked: boolean
  /** Props for the pass under a message that carries a spec. */
  passFor: (m: Message) => PassProps | null
  /** Lets the confirmed pass's lead-in change tense once the part is being made. */
  textFor: (m: Message) => string
  onSend: (text: string) => void
  onRetry: () => void
  focusSignal: number
}

export function Chat({
  messages,
  sending,
  error,
  locked,
  passFor,
  textFor,
  onSend,
  onRetry,
  focusSignal,
}: Props) {
  const [text, setText] = useState('')
  const input = useRef<HTMLTextAreaElement>(null)
  const end = useRef<HTMLDivElement>(null)

  useEffect(() => {
    end.current?.scrollIntoView({ block: 'end' })
  }, [messages.length, sending])

  useEffect(() => {
    if (focusSignal > 0) input.current?.focus()
  }, [focusSignal])

  const submit = (value: string) => {
    const trimmed = value.trim()
    if (!trimmed || sending || locked) return
    onSend(trimmed)
    setText('')
  }

  const onSubmit = (e: FormEvent) => {
    e.preventDefault()
    submit(text)
  }

  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit(text)
    }
  }

  return (
    <section className="chat" aria-label="Conversation">
      <div className="chat__scroll">
        {messages.length === 0 ? (
          <div className="chat__empty">
            <h1 className="chat__hello">What do you need to print?</h1>
            <p className="chat__intro">
              Describe the part in your own words: what it's for and roughly how big. I'll ask
              about anything I need, then check the part can actually be printed.
            </p>
            <ul className="chat__examples" aria-label="Examples">
              {EXAMPLES.map((ex) => (
                <li key={ex}>
                  <button type="button" onClick={() => submit(ex)}>
                    {ex}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        ) : (
          <ol className="chat__log">
            {messages.map((m) => {
              const pass = passFor(m)
              return (
                <li key={m.id} className={`msg msg--${m.role}`}>
                  <p className="msg__text">{textFor(m)}</p>
                  {pass && <SpecPass {...pass} onChange={() => input.current?.focus()} />}
                </li>
              )
            })}
            {sending && (
              <li className="msg msg--assistant msg--typing" aria-live="polite">
                <span className="visually-hidden">Printino is replying</span>
                <span className="dots" aria-hidden="true">
                  <i />
                  <i />
                  <i />
                </span>
              </li>
            )}
          </ol>
        )}
        {error && (
          <div className="chat__error" role="alert">
            <p>{error}</p>
            <button type="button" className="btn btn--ghost" onClick={onRetry}>
              <RotateCcw size={16} aria-hidden="true" /> Try again
            </button>
          </div>
        )}
        <div ref={end} />
      </div>

      <form className="composer" onSubmit={onSubmit}>
        <label htmlFor="composer-input" className="visually-hidden">
          Message
        </label>
        <textarea
          id="composer-input"
          ref={input}
          rows={1}
          value={text}
          disabled={locked}
          placeholder={
            locked
              ? 'Making your part. You can change it once the checks finish.'
              : 'Describe the part, or ask to change it…'
          }
          onChange={(e) => setText(e.target.value)}
          onKeyDown={onKeyDown}
        />
        <button
          type="submit"
          className="composer__send"
          aria-label="Send"
          disabled={!text.trim() || sending || locked}
        >
          <ArrowUp size={20} aria-hidden="true" />
        </button>
      </form>
    </section>
  )
}
