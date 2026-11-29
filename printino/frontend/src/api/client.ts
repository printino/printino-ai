import type {
  CadSpec,
  ChatMessage,
  ChatTurnResponse,
  PartSummary,
  RunEvent,
  Scenario,
} from './types'

export class ApiError extends Error {
  readonly status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(path, {
      ...init,
      headers: { 'content-type': 'application/json', ...init?.headers },
    })
  } catch {
    throw new ApiError(0, "Can't reach Printino. Check your connection and try again.")
  }
  if (!res.ok) {
    throw new ApiError(res.status, `Printino answered with an error (${res.status}). Try again.`)
  }
  return (await res.json()) as T
}

export const getParts = () => request<PartSummary[]>('/api/parts')

export const sendChat = (messages: ChatMessage[]) =>
  request<ChatTurnResponse>('/api/chat', { method: 'POST', body: JSON.stringify({ messages }) })

export const createRun = (spec: CadSpec, scenario?: Scenario) =>
  request<{ run_id: string }>(`/api/runs${scenario ? `?scenario=${scenario}` : ''}`, {
    method: 'POST',
    body: JSON.stringify(spec),
  })

export const stlUrl = (runId: string) => `/api/runs/${runId}/stl`

/** Streams a run's step events. Returns a function that stops listening. */
export function subscribeRun(
  runId: string,
  handlers: { onEvent: (e: RunEvent) => void; onEnd: () => void; onError: () => void },
): () => void {
  const source = new EventSource(`/api/runs/${runId}/events`)
  let ended = false
  source.addEventListener('step', (msg) => {
    handlers.onEvent(JSON.parse((msg as MessageEvent<string>).data) as RunEvent)
  })
  source.addEventListener('end', () => {
    ended = true
    source.close()
    handlers.onEnd()
  })
  source.onerror = () => {
    if (ended) return
    source.close()
    handlers.onError()
  }
  return () => source.close()
}
