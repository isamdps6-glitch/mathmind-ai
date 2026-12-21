import { useEffect, useState, useSyncExternalStore, type ReactNode } from 'react'
import { LoaderCircle, WifiOff } from 'lucide-react'
import { backendConnection } from '@/services/connection'
import { config } from '@/config/env'
import { Button } from '@/components/ui/Button'

export function BackendConnectionGate({ children }: { children: ReactNode }) {
  const state = useSyncExternalStore(backendConnection.subscribe, backendConnection.getSnapshot)
  const [started, setStarted] = useState(config.useMockData)
  const [retry, setRetry] = useState(0)
  useEffect(() => {
    if (config.useMockData) return
    let alive = true
    backendConnection.ensureReady().then(() => { if (alive) setStarted(true) }).catch(() => undefined)
    return () => { alive = false }
  }, [retry])
  useEffect(() => {
    if (config.useMockData) return
    const reconnect = () => { backendConnection.ensureReady(true).then(() => setStarted(true)).catch(() => undefined) }
    window.addEventListener('online', reconnect)
    return () => window.removeEventListener('online', reconnect)
  }, [])

  if (config.useMockData) return <>{children}</>
  const failed = state === 'offline' || state === 'unavailable'
  const title = state === 'offline' ? 'You appear to be offline' : failed ? 'Let’s reconnect' : state === 'waiting' ? 'The server may be waking up' : 'Connecting to MathMind'
  const message = state === 'offline'
    ? 'Check your internet connection. We’ll reconnect automatically when you’re back online.'
    : failed ? 'The connection is taking longer than expected. Your saved work is still stored. Try again in a moment.'
    : 'The first visit after a quiet period can take about a minute. We’re checking the connection automatically—there’s no need to refresh.'
  const onRetry = () => {
    backendConnection.ensureReady(true).then(() => setStarted(true)).catch(() => undefined)
    setRetry(value => value + 1)
  }
  if (!started) return <main className="flex min-h-screen items-center justify-center bg-[#fafafa] px-5 py-10">
    <section aria-labelledby="connection-title" className="w-full max-w-md rounded-2xl border border-line bg-white p-7 shadow-sm sm:p-9">
      <p className="heading mb-8 text-lg font-semibold text-accent-700">MathMind AI</p>
      {failed ? <WifiOff aria-hidden="true" className="mb-5 h-7 w-7 text-charcoal-muted" /> : <LoaderCircle aria-hidden="true" className="mb-5 h-7 w-7 animate-spin text-accent-600" />}
      <div role="status" aria-live="polite"><h1 id="connection-title" className="heading text-2xl font-semibold">{title}</h1><p className="mt-3 text-sm leading-7 text-charcoal-muted">{message}</p></div>
      {failed && <Button onClick={onRetry} className="mt-6 min-h-11">Retry connection</Button>}
    </section>
  </main>
  return <>
    {state !== 'ready' && state !== 'idle' && <aside aria-label="Server connection" className="sticky top-0 z-[80] border-b border-amber-200 bg-amber-50 px-4 py-3 text-sm text-charcoal">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 gap-y-2"><p role="status" aria-live="polite" className="flex-1"><strong>{title}.</strong> {failed ? 'Check your connection and retry. Keep this page open.' : 'Reconnecting automatically. Keep this page open; test timers continue to run.'}</p>{failed && <Button size="sm" variant="secondary" onClick={onRetry}>Retry connection</Button>}</div>
    </aside>}
    {children}
  </>
}
