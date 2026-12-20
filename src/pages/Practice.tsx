import { NumericAnswer } from '@/components/questions/NumericAnswer'
import { QuestionStimulus } from '@/components/questions/QuestionStimulus'
import { QuestionSource } from '@/components/questions/QuestionSource'
import { QuestionTools } from '@/components/questions/QuestionTools'
import { DesmosCalculator } from '@/components/questions/DesmosCalculator'
import { validNumeric } from '@/lib/numeric'
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import {
  Brain,
  CheckCircle2,
  ChevronRight,
  Clock,
  Flag,
  Lightbulb,
  Loader2,
  RotateCcw,
  Sparkles,
  XCircle,
} from 'lucide-react'
import { Card, CardHeader } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge, DifficultyBadge, TopicBadge } from '@/components/ui/Badge'
import { DataBadge } from '@/components/ui/DataBadge'
import { ErrorState } from '@/components/ui/States'
import { getNextQuestion, isMockMode, submitAttempt, request } from '@/services/api'
import { MathText } from '@/components/ui/MathText'
import { config } from '@/config/env'
import { ERROR_CATEGORY_LABELS, type AttemptResult, type Question, type TopicId } from '@/types'
import { TOPICS, topicName } from '@/config/topics'
import { cx, mmss, pct } from '@/lib/format'

interface SessionEntry {
  question: Question
  isCorrect: boolean
  timeSpent: number
}

const VALID_TOPICS = new Set(TOPICS.map((t) => t.id))

export function Practice() {
  const [searchParams, setSearchParams] = useSearchParams()
  const topicParam = searchParams.get('topic')
  const subtopic = searchParams.get('subtopic') || undefined
  const filter = searchParams.get('filter') || undefined
  const requestedQuestion = searchParams.get('question') || undefined
  const topic: TopicId | undefined =
    topicParam && VALID_TOPICS.has(topicParam as TopicId)
      ? (topicParam as TopicId)
      : undefined

  const [question, setQuestion] = useState<Question | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [saveError, setSaveError] = useState<string | null>(null)
  const [selected, setSelected] = useState<string | null>(null)
  const [result, setResult] = useState<AttemptResult | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [elapsed, setElapsed] = useState(0)
  const [session, setSession] = useState<SessionEntry[]>([])
  const [ended, setEnded] = useState(false)

  const seenIds = useRef<string[]>([])
  const sessionRequest = useRef<Promise<{ id: string }> | null>(null)

  const loadQuestion = useCallback(async () => {
    setLoading(true)
    setError(null)
    setSaveError(null)
    setSelected(null)
    setResult(null)
    setElapsed(0)
    try {
      if (!isMockMode && !sessionRequest.current) {
        sessionRequest.current = request<{ id: string }>(`/api/practice-sessions/${config.defaultStudentId}`, { method: 'POST' })
      }
      if (sessionRequest.current) await sessionRequest.current
      const q = requestedQuestion && !seenIds.current.includes(requestedQuestion) && !isMockMode
        ? await request<Question>(`/api/practice-question/${config.defaultStudentId}/${encodeURIComponent(requestedQuestion)}`)
        : await getNextQuestion(config.defaultStudentId, {
        topic,
        subtopic,
        filter,
        excludeIds: seenIds.current,
      })
      seenIds.current = [...seenIds.current, q.id]
      setQuestion(q)
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setLoading(false)
    }
  }, [topic, subtopic, filter, requestedQuestion])

  useEffect(() => {
    loadQuestion()
  }, [loadQuestion])

  // Count time until the attempt is submitted.
  useEffect(() => {
    if (loading || result || ended) return
    const id = window.setInterval(() => setElapsed((e) => e + 1), 1000)
    return () => window.clearInterval(id)
  }, [loading, result, ended])

  async function handleSubmit() {
    if (!question || selected == null || (question.responseType === 'student-produced' && !validNumeric(selected))) return
    setSubmitting(true)
    setSaveError(null)
    try {
      const res = await submitAttempt({
        sessionId: (await sessionRequest.current)?.id,
        studentId: config.defaultStudentId,
        questionId: question.id,
        selectedOptionId: selected,
        timeSpentSeconds: elapsed,
      })
      setResult(res)
      setSession((s) => [
        ...s,
        { question, isCorrect: res.attempt.isCorrect, timeSpent: elapsed },
      ])
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : String(err))
    } finally {
      setSubmitting(false)
    }
  }

  function restartSession() {
    sessionRequest.current = null
    seenIds.current = []
    setSession([])
    setEnded(false)
    loadQuestion()
  }

  async function endSession() {
    setSubmitting(true)
    try {
      const current = await sessionRequest.current
      if (current) await request(`/api/practice-sessions/${config.defaultStudentId}/${current.id}/end`, { method: 'POST' })
      setEnded(true)
    } catch (err) { setSaveError((err as Error).message) } finally { setSubmitting(false) }
  }

  if (error) return <div className="space-y-4"><ErrorState message={error} onRetry={loadQuestion} /><Link className="inline-block text-sm text-accent-700 underline" to="/practice">Practise across all questions →</Link><Link className="ml-5 inline-block text-sm text-accent-700 underline" to="/review?filter=mistakes">Open mistake review →</Link></div>

  // ---- Session summary ----------------------------------------------------
  if (ended) {
    const total = session.length
    const correct = session.filter((e) => e.isCorrect).length
    const accuracy = total ? correct / total : 0
    const totalTime = session.reduce((sum, e) => sum + e.timeSpent, 0)
    const byTopic = session.reduce<Record<string, { c: number; t: number }>>((acc, e) => {
      const key = e.question.topic
      acc[key] = acc[key] ?? { c: 0, t: 0 }
      acc[key].t += 1
      if (e.isCorrect) acc[key].c += 1
      return acc
    }, {})

    return (
      <div className="mx-auto max-w-2xl space-y-5">
        <Card className="p-6">
          <CardHeader
            eyebrow="Session complete"
            title="Session summary"
            subtitle="Great work — here's how this session went"
            icon={<Sparkles className="h-4 w-4" />}
            action={<DataBadge variant="live" />}
          />
          <div className="grid grid-cols-3 gap-3">
            <div className="rounded-lg border border-line bg-ink-50/40 p-4 text-center">
              <div className="font-display text-2xl font-semibold text-charcoal tnum">{total}</div>
              <div className="mt-0.5 text-xs text-charcoal-muted">Questions</div>
            </div>
            <div className="rounded-lg border border-line bg-ink-50/40 p-4 text-center">
              <div className="font-display text-2xl font-semibold text-accent-600 tnum">{pct(accuracy)}</div>
              <div className="mt-0.5 text-xs text-charcoal-muted">Accuracy</div>
            </div>
            <div className="rounded-lg border border-line bg-ink-50/40 p-4 text-center">
              <div className="font-display text-2xl font-semibold text-charcoal tnum">{mmss(totalTime)}</div>
              <div className="mt-0.5 text-xs text-charcoal-muted">Total time</div>
            </div>
          </div>

          {total > 0 && (
            <div className="mt-5">
              <p className="eyebrow mb-2">By topic</p>
              <div className="space-y-2">
                {Object.entries(byTopic).map(([t, v]) => (
                  <div
                    key={t}
                    className="flex items-center justify-between rounded-lg border border-line px-3 py-2 text-sm"
                  >
                    <TopicBadge topic={t as TopicId} />
                    <span className="text-charcoal-muted tnum">
                      {v.c}/{v.t} correct · {pct(v.t ? v.c / v.t : 0)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="mt-6 flex gap-3">
            <Button className="flex-1" onClick={restartSession}>
              <RotateCcw className="h-4 w-4" />
              New session
            </Button>
          </div>
        </Card>
      </div>
    )
  }

  const isCorrect = result?.attempt.isCorrect ?? false
  const sessionCorrect = session.filter((e) => e.isCorrect).length

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <label className="test-label max-w-xs">Question selection<select value={filter ?? ''} onChange={(e) => { const next = new URLSearchParams(searchParams); next.delete('question'); e.target.value ? next.set('filter',e.target.value) : next.delete('filter'); setSearchParams(next) }}><option value="">Adaptive practice</option><option value="unseen">Unseen questions</option><option value="incorrect">Previously incorrect</option><option value="due">Due for review</option><option value="bookmarked">Bookmarked</option></select></label>
      {saveError && <p role="alert" className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">Your answer is still on screen. Saving failed: {saveError} Try submitting again when connected.</p>}
      {/* Session header */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-accent-50 text-accent-600">
            <Brain className="h-4 w-4" />
          </span>
          <div>
            <p className="text-sm font-semibold text-charcoal">
              Adaptive practice{topic ? ` · ${topicName(topic)}` : ''}
            </p>
            <p className="text-xs text-charcoal-muted tnum">
              {session.length > 0
                ? `${sessionCorrect}/${session.length} correct this session`
                : 'Questions adapt to your performance'}
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <DesmosCalculator />
          {topic && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setSearchParams({})}
              className="text-charcoal-muted"
            >
              All topics
            </Button>
          )}
          {session.length > 0 && (
            <Button variant="secondary" size="sm" disabled={submitting} onClick={endSession}>
              <Flag className="h-3.5 w-3.5" />
              End session
            </Button>
          )}
        </div>
      </div>

      {isMockMode && (
        <div className="flex items-start gap-2.5 rounded-lg border border-line bg-ink-50/50 px-3 py-2.5 text-xs leading-relaxed text-charcoal-muted">
          <DataBadge variant="demo" className="mt-px shrink-0" />
          <span>
            When connected to the API, question selection uses BKT mastery estimates
            and a transparent adaptive heuristic. This is not a trained model; your
            answers are scored and recorded by the backend.
          </span>
        </div>
      )}

      {loading || !question ? (
        <Card>
          <div className="flex min-h-[260px] items-center justify-center gap-2 text-charcoal-muted">
            <Loader2 className="h-5 w-5 animate-spin text-accent-500" />
            <span className="text-sm">Selecting your next question…</span>
          </div>
        </Card>
      ) : (
        <>
          <Card>
            <div className="mb-4 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <TopicBadge topic={question.topic} />
                <DifficultyBadge difficulty={question.difficulty} />
              </div>
              <span className="flex items-center gap-1.5 text-xs font-medium text-charcoal-muted tnum">
                <Clock className="h-3.5 w-3.5" />
                {mmss(elapsed)}
              </span>
            </div>

            <p className="text-[17px] font-medium leading-relaxed text-charcoal">
                <MathText>{question.prompt}</MathText>
            </p>

            <QuestionStimulus stimulus={question.stimulus} />
            {question.responseType === 'student-produced' ? <NumericAnswer value={selected ?? ''} onChange={setSelected} disabled={!!result} correct={result?.correctOptionId} /> : <div className="mt-5 space-y-2.5">
              {question.options.map((opt) => {
                const isSelected = selected === opt.id
                const isAnswer = opt.id === result?.correctOptionId
                const isWrongChoice = result && isSelected && !isCorrect

                let stateClass = 'border-line hover:border-ink-200 hover:bg-ink-50/50'
                if (result) {
                  if (isAnswer) stateClass = 'border-emerald-400 bg-emerald-50'
                  else if (isWrongChoice) stateClass = 'border-red-300 bg-red-50'
                  else stateClass = 'border-line opacity-70'
                } else if (isSelected) {
                  stateClass = 'border-accent-500 bg-accent-50 ring-1 ring-accent-200'
                }

                return (
                  <button
                    key={opt.id}
                    disabled={!!result}
                    onClick={() => setSelected(opt.id)}
                    className={cx(
                      'flex w-full items-center gap-3 rounded-lg border p-3.5 text-left transition-colors disabled:cursor-default',
                      stateClass,
                    )}
                  >
                    <span
                      className={cx(
                        'flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-xs font-semibold uppercase',
                        isSelected && !result && 'border-accent-500 bg-accent-600 text-white',
                        result && isAnswer && 'border-emerald-500 bg-emerald-500 text-white',
                        result && isWrongChoice && 'border-red-400 bg-red-400 text-white',
                        !isSelected && !result && 'border-ink-200 text-charcoal-muted',
                      )}
                    >
                      {opt.id}
                    </span>
                    <span className="flex-1 text-sm text-charcoal">{opt.text}</span>
                    {result && isAnswer && (
                      <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                    )}
                    {result && isWrongChoice && <XCircle className="h-4 w-4 text-red-400" />}
                  </button>
                )
              })}
            </div>}
            <QuestionSource question={question} />
            <QuestionTools question={question} />
          </Card>

          {/* Feedback + explanation */}
          {result && (
            <Card
              className={cx(
                'border-l-4',
                isCorrect ? '!border-l-emerald-400' : '!border-l-red-400',
              )}
            >
              <div className="flex items-center gap-2">
                {isCorrect ? (
                  <>
                    <CheckCircle2 className="h-5 w-5 text-emerald-500" />
                    <span className="text-sm font-semibold text-emerald-700">Correct!</span>
                  </>
                ) : (
                  <>
                    <XCircle className="h-5 w-5 text-red-500" />
                    <span className="text-sm font-semibold text-red-700">Not quite</span>
                  </>
                )}
                {!isCorrect && result.attempt.errorCategory && (
                  <Badge tone="amber" className="ml-1">
                    {ERROR_CATEGORY_LABELS[result.attempt.errorCategory]}
                  </Badge>
                )}
              </div>

              <div className="mt-4">
                <p className="mb-2 flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-charcoal-muted">
                  <Lightbulb className="h-3.5 w-3.5 text-accent-500" />
                  Step-by-step explanation
                </p>
                <ol className="space-y-2">
                  {result.explanationSteps.map((step, i) => (
                    <li key={i} className="flex gap-3">
                      <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-accent-100 text-[11px] font-semibold text-accent-700">
                        {i + 1}
                      </span>
                      <span className="text-sm leading-relaxed text-charcoal-light">{step}</span>
                    </li>
                  ))}
                </ol>
              </div>
            </Card>
          )}

          {/* Action bar */}
          <div className="flex justify-end">
            {result ? (
              <Button onClick={loadQuestion}>
                Next question
                <ChevronRight className="h-4 w-4" />
              </Button>
            ) : (
              <Button onClick={handleSubmit} disabled={selected == null || submitting || (question.responseType === 'student-produced' && !validNumeric(selected))}>
                {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
                Submit answer
              </Button>
            )}
          </div>
        </>
      )}
    </div>
  )
}
