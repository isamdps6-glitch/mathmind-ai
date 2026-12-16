/**
 * Shared Recharts presentation tokens.
 *
 * Importing these keeps axes, gridlines, tooltips and cursors identical on
 * every page so the charts read as one consistent system.
 */

export const axisProps = {
  tickLine: false,
  axisLine: false,
  tick: { fontSize: 11, fill: '#9096a1' },
} as const

export const gridProps = {
  strokeDasharray: '2 6',
  stroke: '#eef0f3',
  vertical: false,
} as const

/** Soft fill highlight behind the hovered bar. */
export const barCursor = { fill: 'rgba(124, 58, 237, 0.06)' } as const

/** Thin guide line for line/area hover. */
export const lineCursor = { stroke: '#dcdce2', strokeWidth: 1 } as const

export const tooltipContentStyle = {
  borderRadius: 10,
  border: '1px solid #ececef',
  boxShadow: '0 8px 20px -8px rgba(16, 24, 40, 0.14)',
  padding: '8px 12px',
  fontSize: 12,
} as const

export const legendStyle = { fontSize: 12, paddingTop: 4 } as const

/** Format a 0–100 numeric tick as a percentage. */
export const pctTick = (v: number) => `${v}%`
