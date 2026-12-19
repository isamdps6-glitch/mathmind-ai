import { skillName } from '@/config/skills'
import { useSearchParams, Link } from 'react-router-dom'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { ErrorState, LoadingState } from '@/components/ui/States'
import { MathText } from '@/components/ui/MathText'
import { useAsync } from '@/hooks/useAsync'
import { getReview } from '@/services/study'
import { isMockMode } from '@/services/api'

const FILTERS = [['due','Due for review'],['incorrect','Still incorrect'],['mistakes','All past mistakes'],['bookmarked','Bookmarks'],['unseen','Unseen questions']]
export function Review() {
  const [params,setParams] = useSearchParams(); const filter = FILTERS.some(([f]) => f === params.get('filter')) ? params.get('filter')! : 'due'
  const offset = Math.max(0, Number(params.get('offset')) || 0)
  const { data,loading,error,reload } = useAsync(() => getReview(filter,offset),[filter,offset])
  if (isMockMode) return <Card>Connect to the live backend to save and review mistakes.</Card>
  return <div className="space-y-5"><div><p className="eyebrow">Mistakes become a study plan</p><h2 className="heading mt-2 text-3xl font-semibold">Review, retry, remember.</h2><p className="mt-3 max-w-2xl text-sm text-charcoal-muted">Wrong answers are saved automatically. A successful retry moves the next review to 3, 7, 14 or 30 days; another mistake brings it back to a 1-day interval. This schedule is a fixed study heuristic.</p></div><div className="flex flex-wrap gap-2">{FILTERS.map(([id,label]) => <Button key={id} variant={filter === id ? 'primary' : 'secondary'} onClick={() => setParams({ filter:id })}>{label}</Button>)}</div>
    {loading ? <LoadingState label="Loading your review list…" /> : error || !data ? <ErrorState message={error ?? 'No review data'} onRetry={reload} /> : <><p className="text-xs text-charcoal-muted">{data.total} questions · showing {data.items.length ? offset + 1 : 0}–{offset + data.items.length}</p>{data.items.length ? data.items.map((q) => <Card key={q.questionId}><div className="mb-3 flex flex-wrap gap-x-3 gap-y-1 text-xs text-charcoal-muted"><span className="capitalize">{skillName(q.subtopic)}</span><span>{q.difficulty}</span>{q.archived && <span>Archived historical item</span>}{q.bookmarked && <span>Bookmarked</span>}{q.wrongCount > 0 && <span>{q.wrongCount} incorrect attempts</span>}{q.dueAt && <span>Next review: {new Date(q.dueAt).toLocaleDateString()}</span>}</div><p className="text-sm font-medium leading-relaxed"><MathText>{q.prompt}</MathText></p><div className="mt-4 flex flex-wrap gap-4 text-sm"><Link className="font-medium text-accent-700 underline" to={`/practice?question=${q.questionId}`}>{q.seen ? 'Retry this question' : 'Try this question'} →</Link><Link className="text-charcoal-muted underline" to={`/lessons?skill=${q.subtopic}`}>Review the concept</Link></div></Card>) : <Card><h3 className="font-semibold">Nothing in this list yet</h3><p className="mt-2 text-sm text-charcoal-muted">Completed practice will build your review history. You can also browse unseen questions or bookmark something to revisit.</p><Link className="mt-4 block text-sm text-accent-700 underline" to="/practice">Start focused practice →</Link></Card>}
      <div className="flex gap-3"><Button variant="secondary" disabled={offset === 0} onClick={() => setParams({ filter,offset:String(Math.max(0,offset-30)) })}>Previous</Button><Button variant="secondary" disabled={offset + data.items.length >= data.total} onClick={() => setParams({ filter,offset:String(offset+30) })}>Next page</Button></div></>}
  </div>
}
