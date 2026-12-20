import { useEffect, useId, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react'
import { createPortal } from 'react-dom'
import { Calculator, ExternalLink, GripHorizontal, Loader2, Maximize2, Minimize2, RotateCcw, X } from 'lucide-react'

// Official assessment practice calculator, isolated from MathMind's document.
// No question text, learner identifiers or session credentials enter this URL.
const DESMOS_URL = 'https://www.desmos.com/testing/collegeboard/graphing'
type Position = { left: number; top: number }

export function DesmosCalculator() {
  const id = useId()
  const [open, setOpen] = useState(false)
  const [opened, setOpened] = useState(false)
  const [expanded, setExpanded] = useState(false)
  const [small, setSmall] = useState(() => window.matchMedia('(max-width: 639px)').matches)
  const [loaded, setLoaded] = useState(false)
  const [reload, setReload] = useState(0)
  const [position, setPosition] = useState<Position | null>(null)
  const trigger = useRef<HTMLButtonElement>(null)
  const close = useRef<HTMLButtonElement>(null)
  const lastControl = useRef<HTMLButtonElement>(null)
  const panel = useRef<HTMLElement>(null)
  const drag = useRef<{ x: number; y: number; left: number; top: number; width: number; height: number } | null>(null)
  const modal = small || expanded

  function hide() {
    setOpen(false)
  }

  function constrain(left: number, top: number, width: number, height: number) {
    return { left: Math.max(8, Math.min(left, window.innerWidth - width - 8)),
      top: Math.max(8, Math.min(top, window.innerHeight - height - 8)) }
  }

  useEffect(() => {
    const resize = () => {
      const mobile = window.matchMedia('(max-width: 639px)').matches
      setSmall(mobile)
      setPosition(previous => {
        if (mobile) return null
        if (!previous) return previous
        return constrain(previous.left, previous.top, Math.min(640, window.innerWidth - 32), Math.min(620, window.innerHeight - 96))
      })
    }
    window.addEventListener('resize', resize)
    return () => window.removeEventListener('resize', resize)
  }, [])

  useEffect(() => {
    if (!open) { if (opened) trigger.current?.focus({ preventScroll: true }); return }
    close.current?.focus({ preventScroll: true })
    const escape = (event: globalThis.KeyboardEvent) => {
      // Desmos handles its own keyboard events inside the cross-origin frame.
      if (event.key === 'Escape' && !event.defaultPrevented) {
        event.preventDefault(); setOpen(false)
      }
    }
    document.addEventListener('keydown', escape)
    return () => document.removeEventListener('keydown', escape)
  }, [open, opened])

  useEffect(() => {
    if (!open || !modal) return
    const root = document.getElementById('root')
    if (!root) return
    const previous = root.inert
    const previousOverflow = document.body.style.overflow
    root.inert = true
    document.body.style.overflow = 'hidden'
    return () => { root.inert = previous; document.body.style.overflow = previousOverflow }
  }, [open, modal])

  function startDrag(event: PointerEvent<HTMLButtonElement>) {
    if (small || expanded || event.button !== 0 || !panel.current) return
    const box = panel.current.getBoundingClientRect()
    drag.current = { x: event.clientX, y: event.clientY, left: box.left, top: box.top, width: box.width, height: box.height }
    event.currentTarget.setPointerCapture(event.pointerId)
    event.currentTarget.focus({ preventScroll: true })
    event.preventDefault()
  }

  function moveDrag(event: PointerEvent<HTMLButtonElement>) {
    const start = drag.current
    if (start) setPosition(constrain(start.left + event.clientX - start.x, start.top + event.clientY - start.y, start.width, start.height))
  }

  function moveWithKeys(event: KeyboardEvent<HTMLButtonElement>) {
    const deltas: Record<string, [number, number]> = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, -24], ArrowDown: [0, 24] }
    const delta = deltas[event.key]
    if (!delta || !panel.current || small || expanded) return
    event.preventDefault()
    const box = panel.current.getBoundingClientRect()
    setPosition(constrain(box.left + delta[0], box.top + delta[1], box.width, box.height))
  }

  return <>
    <button ref={trigger} type="button" aria-expanded={open} aria-haspopup="dialog" aria-controls={`desmos-${id}`}
      onClick={() => { if (open) hide(); else { setOpened(true); setOpen(true) } }}
      className="inline-flex min-h-11 items-center gap-2 rounded-lg border border-line bg-white px-3 text-xs font-semibold text-charcoal hover:border-accent-300 hover:bg-accent-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-accent-500">
      <Calculator className="h-4 w-4 text-accent-600" aria-hidden="true" /> Desmos calculator
    </button>
    {opened && createPortal(<section ref={panel} id={`desmos-${id}`} role="dialog" aria-labelledby={`desmos-title-${id}`} aria-modal={modal || undefined}
      hidden={!open} className={`desmos-panel${expanded ? ' desmos-panel-expanded' : ''}`}
      style={!small && !expanded && position ? { left: position.left, top: position.top, right: 'auto' } : undefined}>
      {modal && <span tabIndex={0} className="sr-only" onFocus={() => lastControl.current?.focus()} aria-label="Return to calculator controls" />}
      <header className="flex shrink-0 items-center gap-1 border-b border-line bg-white px-2 py-1.5">
        <button type="button" aria-label="Move calculator" title="Drag to move, or use arrow keys" className="hidden h-11 w-9 shrink-0 touch-none items-center justify-center rounded-lg text-charcoal-muted hover:bg-ink-50 sm:flex"
          disabled={expanded} onPointerDown={startDrag} onPointerMove={moveDrag} onPointerUp={() => { drag.current = null }} onPointerCancel={() => { drag.current = null }} onKeyDown={moveWithKeys}>
          <GripHorizontal className="h-4 w-4" aria-hidden="true" />
        </button>
        <h2 id={`desmos-title-${id}`} className="min-w-0 flex-1 pl-1 text-sm font-semibold">Desmos graphing calculator</h2>
        <button type="button" aria-label={expanded ? 'Restore calculator size' : 'Expand calculator'} onClick={() => setExpanded(value => !value)} className="hidden h-11 w-11 shrink-0 items-center justify-center rounded-lg hover:bg-ink-50 sm:flex">
          {expanded ? <Minimize2 className="h-4 w-4" aria-hidden="true" /> : <Maximize2 className="h-4 w-4" aria-hidden="true" />}
        </button>
        <button ref={close} type="button" aria-label="Close calculator" onClick={hide} className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg hover:bg-ink-50"><X className="h-5 w-5" aria-hidden="true" /></button>
      </header>
      <div className="relative min-h-0 flex-1 bg-white">
        {!loaded && <p role="status" className="pointer-events-none absolute inset-x-3 top-3 z-10 flex items-center justify-center gap-2 rounded-lg border border-line bg-white p-3 text-xs shadow-sm"><Loader2 className="h-4 w-4 animate-spin" /> Loading Desmos…</p>}
        <iframe key={reload} src={DESMOS_URL} title="Desmos College Board graphing calculator" referrerPolicy="no-referrer" sandbox="allow-scripts allow-same-origin allow-popups"
          className="h-full w-full border-0" onLoad={() => setLoaded(true)} onError={() => setLoaded(false)} />
      </div>
      <footer className="flex shrink-0 flex-wrap items-center justify-between gap-x-3 border-t border-line bg-white px-3 py-1.5 text-xs text-charcoal-muted">
        <a href={DESMOS_URL} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center gap-1.5 text-accent-700 underline underline-offset-2">Open Desmos in new tab <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" /></a>
        <button ref={lastControl} type="button" title="Reload calculator; unsaved expressions may be cleared" onClick={() => { setLoaded(false); setReload(value => value + 1) }} className="inline-flex min-h-11 items-center gap-1.5 rounded-lg px-2 hover:bg-ink-50"><RotateCcw className="h-3.5 w-3.5" aria-hidden="true" /> Reload</button>
        <p className="w-full pb-1 leading-5">Internet required. Your question stays open; the test timer keeps running.</p>
      </footer>
      {modal && <span tabIndex={0} className="sr-only" onFocus={() => close.current?.focus()} aria-label="Return to close calculator" />}
    </section>, document.body)}
  </>
}
