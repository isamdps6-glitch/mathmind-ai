/** Small formatting helpers shared across the UI. */

/** 0.712 -> "71%" */
export function pct(value: number, digits = 0): string {
  return `${(value * 100).toFixed(digits)}%`
}

/** 0.06 -> "+6 pts", -0.02 -> "−2 pts" (percentage-point delta). */
export function deltaPts(value: number): string {
  const pts = Math.round(value * 100)
  const sign = pts > 0 ? '+' : pts < 0 ? '−' : ''
  return `${sign}${Math.abs(pts)} pts`
}

/** Seconds -> "m:ss". */
export function mmss(totalSeconds: number): string {
  const m = Math.floor(totalSeconds / 60)
  const s = Math.floor(totalSeconds % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
}

/** ISO date -> "Dec 15, 2026". */
export function formatDate(iso: string): string {
  const d = new Date(iso)
  return d.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

/** ISO date -> "Dec 15". */
export function formatShortDate(iso: string): string {
  const d = new Date(iso)
  return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

export function cx(...parts: Array<string | false | null | undefined>): string {
  return parts.filter(Boolean).join(' ')
}
