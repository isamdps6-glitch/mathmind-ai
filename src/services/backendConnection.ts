export type ConnectionState = 'idle' | 'connecting' | 'waiting' | 'ready' | 'offline' | 'unavailable'

/** Only the public health GET is polled. Account and learning writes are never replayed. */
export class BackendConnection {
  private state: ConnectionState = 'idle'
  private listeners = new Set<() => void>()
  private pending: Promise<void> | null = null
  private checkedAt = -Infinity

  constructor(
    private healthUrl: string,
    private options: {
      fetch?: typeof fetch
      online?: () => boolean
      timeoutMs?: number
      maxWaitMs?: number
      retryMs?: number
      noticeMs?: number
      cacheMs?: number
    } = {},
  ) {}

  subscribe = (listener: () => void) => {
    this.listeners.add(listener)
    return () => { this.listeners.delete(listener) }
  }
  getSnapshot = () => this.state
  private publish(state: ConnectionState) {
    if (this.state === state) return
    this.state = state
    this.listeners.forEach(listener => listener())
  }

  ensureReady(force = false): Promise<void> {
    if (this.pending) return this.pending
    if (!force && Date.now() - this.checkedAt < (this.options.cacheMs ?? 30_000)) return Promise.resolve()
    this.pending = this.probe().finally(() => { this.pending = null })
    return this.pending
  }

  private async probe() {
    this.checkedAt = -Infinity
    this.publish('connecting')
    const deadline = Date.now() + (this.options.maxWaitMs ?? 90_000)
    const notice = setTimeout(() => this.publish('waiting'), this.options.noticeMs ?? 3_000)
    try {
      while (Date.now() < deadline) {
        if (this.options.online?.() === false) {
          this.publish('offline')
          throw new Error('You appear to be offline. Reconnect, then retry.')
        }
        const controller = new AbortController()
        const timer = setTimeout(() => controller.abort(), Math.min(this.options.timeoutMs ?? 10_000, deadline - Date.now()))
        let fatal = false
        try {
          const response = await (this.options.fetch ?? fetch)(this.healthUrl, {
            method: 'GET', cache: 'no-store', credentials: 'omit', signal: controller.signal,
          })
          // A wrong URL or forbidden endpoint needs attention, rather than more polling.
          fatal = [400, 401, 403, 404].includes(response.status)
          if (response.ok && (await response.json()).status === 'ok') {
            this.checkedAt = Date.now()
            this.publish('ready')
            return
          }
        } catch {
          // A sleeping proxy may return HTML, a 5xx, a reset or a timeout.
        } finally { clearTimeout(timer) }
        if (fatal) break
        this.publish('waiting')
        await new Promise(resolve => setTimeout(resolve, Math.min(this.options.retryMs ?? 3_000, Math.max(0, deadline - Date.now()))))
      }
      this.publish('unavailable')
      throw new Error('The server is taking longer than expected. Please retry shortly.')
    } finally { clearTimeout(notice) }
  }

  /** Retry a failed read once after a fresh health check; never repeat a write. */
  async run(url: string, init: RequestInit = {}): Promise<Response> {
    await this.ensureReady()
    const send = () => (this.options.fetch ?? fetch)(url, init)
    if (init.signal?.aborted) throw new DOMException('Request cancelled', 'AbortError')
    const canRetry = ['GET', 'HEAD'].includes((init.method ?? 'GET').toUpperCase())
    let response: Response
    try {
      response = await send()
    } catch (error) {
      if (!canRetry || init.signal?.aborted) throw error
      await this.ensureReady(true)
      if (init.signal?.aborted) throw new DOMException('Request cancelled', 'AbortError')
      return send()
    }
    if (canRetry && [502, 503, 504].includes(response.status)) {
      await this.ensureReady(true)
      if (init.signal?.aborted) throw new DOMException('Request cancelled', 'AbortError')
      return send()
    }
    return response
  }
}
