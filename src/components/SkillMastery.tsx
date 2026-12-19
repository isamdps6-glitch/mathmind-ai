import { skillName } from '@/config/skills'
import { Link } from 'react-router-dom'
import { Card } from './ui/Card'
import { useAsync } from '@/hooks/useAsync'
import { config } from '@/config/env'
import { isMockMode, request } from '@/services/api'
import { pct } from '@/lib/format'
import type { TopicId } from '@/types'
import { topicName } from '@/config/topics'

export interface Skill { topic: TopicId; subtopic: string; mastery: number; observations: number }
export function SkillMastery() {
  const { data, loading, error } = useAsync(() => isMockMode ? Promise.resolve([] as Skill[]) : request<Skill[]>(`/api/skills/${config.defaultStudentId}`), [])
  if (isMockMode) return null
  return <Card><h2 className="font-semibold">Mastery by skill</h2><p className="mt-2 text-xs leading-relaxed text-charcoal-muted">These estimates reflect your recorded answers in each skill. Without practice evidence, the value is a starting estimate rather than a measured skill level.</p>
    {loading && <p className="mt-4 text-sm">Loading skills…</p>}{error && <p role="alert" className="mt-4 text-sm text-red-700">{error}</p>}
    <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{data?.slice().sort((a, b) => a.mastery - b.mastery).map((s) => <Link key={`${s.topic}:${s.subtopic}`} to={`/practice?topic=${s.topic}&subtopic=${s.subtopic}`} className="rounded-lg border border-line p-4 hover:border-accent-300"><div className="flex justify-between gap-2 text-sm"><span className="capitalize">{skillName(s.subtopic)}</span><strong className="tnum">{pct(s.mastery)}</strong></div><p className="mt-2 text-[11px] text-charcoal-muted">{topicName(s.topic)} · {s.observations} observations</p><div className="mt-3 h-1.5 rounded-full bg-ink-50"><div className="h-full rounded-full bg-accent-500" style={{ width: `${s.mastery * 100}%` }} /></div></Link>)}</div></Card>
}
