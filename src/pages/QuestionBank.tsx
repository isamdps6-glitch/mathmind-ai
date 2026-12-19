import { Link } from 'react-router-dom'
import { Card } from '@/components/ui/Card'
import { useAsync } from '@/hooks/useAsync'
import { request, isMockMode } from '@/services/api'
import { LoadingState, ErrorState } from '@/components/ui/States'
import { topicName } from '@/config/topics'
import type { TopicId } from '@/types'
import SOURCES from '../../backend/data/official_sources.json'

interface BankInfo {
  activeCount: number; practiceCount: number; fixedResearchCount: number; familyCount: number; variantsPerFamily: number
  byDomain: Record<string, number>; responseTypes: Record<string, number>
  skills: { id: string; name: string; topic: string; count: number }[]
}
export function QuestionBank() {
  const { data,loading,error,reload } = useAsync(() => request<BankInfo>('/api/question-bank'), [])
  if (loading && !isMockMode) return <LoadingState label="Loading question-bank coverage…" />
  if ((error || !data) && !isMockMode) return <ErrorState message={error ?? 'Question-bank information unavailable'} onRetry={reload} />
  return <div className="space-y-5"><div><p className="eyebrow">Know what you are practising</p><h2 className="heading mt-2 text-3xl font-semibold">Source-linked SAT Math coverage.</h2><p className="mt-3 max-w-3xl text-sm leading-relaxed text-charcoal-muted">{SOURCES.provenanceNotice}</p></div>
    {data && <><div className="grid grid-cols-2 gap-3 lg:grid-cols-4">{[[data.activeCount,'Active items'],[data.practiceCount,'Practice and test items'],[data.familyCount,'Authored problem families'],[data.skills.length,'Official skill areas covered']].map(([v,l]) => <Card key={l}><p className="text-2xl font-semibold tnum">{v}</p><p className="mt-2 text-xs text-charcoal-muted">{l}</p></Card>)}</div><Card><h3 className="font-semibold">How this bank is built and checked</h3><p className="mt-3 text-sm leading-relaxed">The current practice pool contains {data.familyCount} problem families with {data.variantsPerFamily} parameter variants each. It includes {data.responseTypes['multiple-choice']} multiple-choice items and {data.responseTypes['student-produced']} student-produced entries, including tables, coordinate graphs and applied reasoning.</p><p className="mt-3 text-sm leading-relaxed">Numeric answers are checked using exact arithmetic and symbolic solvers. Conceptual study-design answers use explicit rule checks. The {data.fixedResearchCount} fixed research questions are preserved separately. Difficulty labels and research forms are uncalibrated; independent educator review and a consented pilot remain future validation work.</p><div className="mt-4 flex flex-wrap gap-4 text-sm"><Link className="text-accent-700 underline" to="/review?filter=unseen">Browse unseen questions →</Link><Link className="text-accent-700 underline" to="/tests">Build a test →</Link><Link className="text-accent-700 underline" to="/study">Set a study plan →</Link></div></Card><div className="grid gap-3 sm:grid-cols-2">{data.skills.map((s) => <Card key={s.id}><p className="eyebrow">{topicName(s.topic as TopicId)}</p><h3 className="mt-2 text-sm font-semibold">{s.name}</h3><p className="mt-2 text-xs text-charcoal-muted">{s.count} practice items</p><div className="mt-3 flex gap-4 text-xs"><Link className="text-accent-700 underline" to={`/lessons?skill=${s.id}`}>Lesson</Link><Link className="text-accent-700 underline" to={`/practice?topic=${s.topic}&subtopic=${s.id}`}>Focused drill</Link></div></Card>)}</div></>}
    <Card><h3 className="mb-4 font-semibold">Official references and official practice</h3><p className="mb-4 text-xs text-charcoal-muted">Reference review date: {SOURCES.reviewedOn}. {SOURCES.frameworkVersion}. Links to official question banks and Bluebook provide independent official practice; their questions have not been copied into MathMind.</p><div className="space-y-4">{SOURCES.sources.map((s) => <div key={s.id}><a className="text-sm font-medium text-accent-700 underline" href={s.url} target="_blank" rel="noreferrer">{s.publisher} · {s.title} ↗</a><p className="mt-1 text-xs text-charcoal-muted">{s.role}</p></div>)}</div></Card>
  </div>
}
