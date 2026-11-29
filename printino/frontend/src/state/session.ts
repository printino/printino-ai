import type { CadSpec, ChatTurnResponse, RunEvent, ValidationStatus } from '../api/types'

export interface Message {
  id: number
  role: 'user' | 'assistant'
  content: string
  spec?: CadSpec
}

export interface SessionState {
  messages: Message[]
  sending: boolean
  chatError: string | null
  draft: CadSpec | null
  confirmed: CadSpec | null
  runId: string | null
  events: RunEvent[]
  runError: string | null
  /** Highest event seq the user has seen; changes after it hold the alert colour. */
  seenSeq: number
}

export type Action =
  | { type: 'send'; text: string }
  | { type: 'reply'; response: ChatTurnResponse }
  | { type: 'chatFailed'; message: string }
  | { type: 'resend' }
  | { type: 'confirm' }
  | { type: 'runStarted'; runId: string }
  | { type: 'runEvent'; event: RunEvent }
  | { type: 'runFailed'; message: string }
  | { type: 'retry' }
  | { type: 'markSeen' }
  | { type: 'reset' }

export const initialSession: SessionState = {
  messages: [],
  sending: false,
  chatError: null,
  draft: null,
  confirmed: null,
  runId: null,
  events: [],
  runError: null,
  seenSeq: -1,
}

let nextId = 1

export function sessionReducer(state: SessionState, action: Action): SessionState {
  switch (action.type) {
    case 'send':
      return {
        ...state,
        sending: true,
        chatError: null,
        messages: [...state.messages, { id: nextId++, role: 'user', content: action.text }],
      }
    case 'reply': {
      const { reply, draft_spec } = action.response
      return {
        ...state,
        sending: false,
        draft: draft_spec ?? state.draft,
        messages: [
          ...state.messages,
          { id: nextId++, role: 'assistant', content: reply, spec: draft_spec ?? undefined },
        ],
      }
    }
    case 'chatFailed':
      return { ...state, sending: false, chatError: action.message }
    case 'resend':
      return { ...state, sending: true, chatError: null }
    case 'confirm':
      if (!state.draft || state.confirmed) return state
      return { ...state, confirmed: state.draft, runError: null }
    case 'runStarted':
      return { ...state, runId: action.runId, events: [], seenSeq: -1 }
    case 'runEvent': {
      const { event } = action
      if (state.events.some((e) => e.seq === event.seq)) return state
      const messages =
        event.step === 'finish' && event.note
          ? [...state.messages, { id: nextId++, role: 'assistant' as const, content: event.note }]
          : state.messages
      return { ...state, messages, events: [...state.events, event] }
    }
    case 'runFailed':
      return { ...state, runError: action.message }
    case 'retry':
      // Back to the confirmed spec: the same pass can be made again or changed in the chat.
      return { ...state, confirmed: null, runId: null, events: [], runError: null, seenSeq: -1 }
    case 'markSeen': {
      const last = state.events.at(-1)?.seq ?? -1
      return last === state.seenSeq ? state : { ...state, seenSeq: last }
    }
    case 'reset':
      return initialSession
  }
}

export type Phase = 'talking' | 'running' | 'finished'

export function phase(state: SessionState): Phase {
  if (!state.confirmed) return 'talking'
  return finalEvent(state) || state.runError ? 'finished' : 'running'
}

export function finalEvent(state: SessionState): RunEvent | undefined {
  return state.events.find((e) => e.step === 'finish')
}

export function result(state: SessionState): ValidationStatus | null {
  return finalEvent(state)?.result ?? null
}

export const DOWNLOADABLE: ValidationStatus[] = ['printable', 'review_required']

export interface MadeSpec {
  spec: CadSpec
  /** Pass segment key -> seq of the repair that changed it. */
  changedAt: Record<string, number>
}

/** The confirmed spec with every repair applied: what was actually made. */
export function madeSpec(
  state: SessionState,
  segmentKeyFor: (field: string) => string,
): MadeSpec | null {
  if (!state.confirmed) return null
  let spec: CadSpec = state.confirmed
  const changedAt: Record<string, number> = {}
  for (const e of state.events) {
    if (!e.spec_patch) continue
    spec = { ...spec, ...e.spec_patch } as CadSpec
    for (const field of Object.keys(e.spec_patch)) changedAt[segmentKeyFor(field)] = e.seq
  }
  return { spec, changedAt }
}
