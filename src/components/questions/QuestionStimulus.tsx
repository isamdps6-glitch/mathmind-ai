import { useId } from 'react'
import type { Question } from '@/types'

export function QuestionStimulus({ stimulus }: { stimulus: Question['stimulus'] }) {
  const id = useId()
  if (!stimulus) return null
  if (stimulus.kind === 'table') return <div className="my-5 overflow-x-auto"><table className="w-full max-w-lg border-collapse text-sm"><caption className="mb-3 text-left text-xs text-charcoal-muted">{stimulus.caption}</caption><thead><tr>{stimulus.headers?.map((h, i) => <th key={i} scope="col" className="border border-line bg-ink-50 px-3 py-2 text-left">{h || 'Category'}</th>)}</tr></thead><tbody>{stimulus.rows?.map((row, i) => <tr key={i}>{row.map((v, j) => <td key={j} className="border border-line px-3 py-2 tnum">{v}</td>)}</tr>)}</tbody></table></div>
  const lines = stimulus.lines ?? []; const points = stimulus.points ?? []
  const vertices = lines.filter((p) => p.length === 3).map(([a, b, c]) => [-b / (2 * a), c - b * b / (4 * a)])
  const xs = [...points.map((p) => p[0]), ...vertices.map((p) => p[0])]
  const minX = vertices.length ? Math.floor(Math.min(...xs) - 3) : Math.min(-1, Math.floor(Math.min(...xs, 0) - 1))
  const maxX = Math.max(minX + 6, Math.ceil(Math.max(...xs, 3) + 2))
  const evalLine = (p: number[], x: number) => p.length === 2 ? p[0] * x + p[1] : p[0] * x * x + p[1] * x + p[2]
  const samples = lines.flatMap((p) => Array.from({ length: 101 }, (_, i) => [minX + i * (maxX - minX) / 100, evalLine(p, minX + i * (maxX - minX) / 100)]))
  const ys = [...samples.map((p) => p[1]), ...points.map((p) => p[1]), 0]
  const minY = Math.floor(Math.min(...ys) - 1); const maxY = Math.ceil(Math.max(...ys) + 2)
  const sx = (x: number) => 42 + (x - minX) / (maxX - minX) * 370
  const sy = (y: number) => 250 - (y - minY) / (maxY - minY) * 220
  const colors = ['#7c3aed', '#0f766e']
  return <figure className="my-5 max-w-xl rounded-lg border border-line bg-white p-3"><svg viewBox="0 0 460 290" role="img" aria-labelledby={id} className="h-auto w-full"><title id={id}>{stimulus.caption}</title>
    {[0, 1, 2, 3, 4].map((i) => { const x = minX + i * (maxX - minX) / 4; const y = minY + i * (maxY - minY) / 4; return <g key={i} stroke="#e5e7eb"><path d={`M${sx(x)},30 V250 M42,${sy(y)} H412`} /><text x={sx(x)} y="270" textAnchor="middle" fontSize="10" fill="#596174" stroke="none">{Number(x.toFixed(1))}</text><text x="35" y={sy(y) + 3} textAnchor="end" fontSize="10" fill="#596174" stroke="none">{Number(y.toFixed(1))}</text></g> })}
    <path d={`M42,${sy(Math.max(minY, Math.min(maxY, 0)))} H420 M${sx(Math.max(minX, Math.min(maxX, 0)))},25 V255`} stroke="#6b7280" fill="none" />
    {lines.map((p, i) => <path key={i} d={Array.from({ length: 101 }, (_, j) => { const x = minX + j * (maxX - minX) / 100; return `${j ? 'L' : 'M'}${sx(x)},${sy(evalLine(p, x))}` }).join(' ')} stroke={colors[i % 2]} strokeWidth="2.5" fill="none" />)}
    {points.map(([x, y], i) => <g key={i}><circle cx={sx(x)} cy={sy(y)} r="4" fill="#172554" />{points.length <= 2 && <text x={Math.min(365, sx(x) + 7)} y={sy(y) - 7} fontSize="11" fill="#172554">({x}, {y})</text>}</g>)}<text x="435" y="270" fontSize="12">x</text><text x="15" y="20" fontSize="12">y</text></svg>
    <figcaption className="mt-2 text-xs leading-relaxed text-charcoal-muted">{stimulus.caption}</figcaption></figure>
}
