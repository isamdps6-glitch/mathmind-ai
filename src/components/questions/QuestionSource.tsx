import type { Question } from '@/types'
import SOURCES from '../../../backend/data/official_sources.json'

export function QuestionSource({ question }: { question: Question }) {
  const a = question.alignment
  const source = SOURCES.sources.find((s) => s.id === a?.sourceId)
  if (!a || !source) return null
  return <p className="mt-4 text-[11px] leading-relaxed text-charcoal-muted">Original MathMind item · <a className="text-accent-700 underline" href={source.url} target="_blank" rel="noreferrer">College Board skill reference: {a.officialSkill}</a>. Automated answer checks; no College Board endorsement.</p>
}
