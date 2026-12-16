import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Bar,
  BarChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Flag,
  Loader2,
  RotateCcw,
  Timer,
  TrendingDown,
  TrendingUp,
  XCircle,
} from 'lucide-react'
import { Card, CardHeader } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge, DifficultyBadge, TopicBadge } from '@/components/ui/Badge'
import { DataBadge } from '@/components/ui/DataBadge'
import { ErrorState, LoadingState } from '@/components/ui/States'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { axisProps, barCursor, pctTick, tooltipContentStyle } from '@/components/charts/chart'
import { useAsync } from '@/hooks/useAsync'
import { getQuestions, isMockMode, submitAttempt } from '@/services/api'
import { config } from '@/config/env'
import {
  ERROR_CATEGORY_COLORS,
  TOPIC_COLORS,
  topicName,
} from '@/config/topics'
import { cx, mmss, pct } from '@/lib/format'
import {
  ERROR_CATEGORY_LABELS,
  type ErrorCategory,
  type Question,
  type TopicId,
} from '@/types'

type Phase = 'config' | 'active' | 'results'

const LENGTH_OPTIONS = [6, 9, 12]

/**
 * Outcome of a single diagnostic question, as scored and classified by the
 * backend. `isCorrect` and `errorCategory` come from the API (POST
 * /api/attempts); the category is derived from authored distractor metadata,
 * not a trained ML model, and may be null when the chosen distractor has no
 * associated misconception label.
 */
interface QuestionOutcome {
  question: Question
  selectedOptionId: string | null
  isCorrect: boolean
  errorCategory: ErrorCategory | null
}

export function Diagnostic() {
  const navigate = useNavigate()
  const { data: allQuestions, loading, error, reload } = useAsync(() => getQuestions(), [])

  const [phase, setPhase] = useState<Phase>('config')
  const [length, setLength] = useState(9)
  const [questions, setQuestions] = useState<Question[]>([])
  const [current, setCurrent] = useState(0)
  const [answers, setAnswers] = useState<Record<string, string>>({})
  const [timePerQuestion, setTimePerQuestion] = useState<Record<string, number>>({})
  const [elapsed, setElapsed] = useState(0)
  const [outcomes, setOutcomes] = useState<QuestionOutcome[]>([])
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState<string | null>(null)

  const currentRef = useRef(current)
  currentRef.current = current

  // Timer: increments total elapsed and the active question's time budget.
  useEffect(() => {
    if (phase !== 'active') return
    const id = window.setInterval(() => {
      setElapsed((e) => e + 1)
      setQuestions((qs) => {
        const q = qs[currentRef.current]
        if (q) {
          setTimePerQuestion((prev) => ({
            ...prev,
            [q.id]: (prev[q.id] ?? 0) + 1,
          }))
        }
        return qs
      })
    }, 1000)
    return () => window.clearInterval(id)
  }, [phase])

  if (loading) return <LoadingState label="Preparing the assessment…" />
  if (error || !allQuestions)
    return <ErrorState message={error ?? 'No questions available'} onRetry={reload} />

  function startAssessment() {
    const all = allQuestions ?? []
    // Round-robin across topics so the assessment spans all four domains rather
    // than loading up on whichever topic happens to come first in the bank.
    const pools = new Map<string, Question[]>()
    for (const q of all) {
      const arr = pools.get(q.topic) ?? []
      arr.push(q)
      pools.set(q.topic, arr)
    }
    const queues = [...pools.values()]
    const selected: Question[] = []
    let i = 0
    while (selected.length < length && queues.some((q) => q.length > 0)) {
      const queue = queues[i % queues.length]
      const next = queue.shift()
      if (next) selected.push(next)
      i += 1
    }
    setQuestions(selected)
    setAnswers({})
    setTimePerQuestion({})
    setElapsed(0)
    setCurrent(0)
    setPhase('active')
  }

  function reset() {
    setPhase('config')
    setQuestions([])
    setAnswers({})
    setTimePerQuestion({})
    setElapsed(0)
    setCurrent(0)
    setOutcomes([])
    setSubmitError(null)
  }

  /**
   * Submit every answered question to the backend so the attempts persist and
   * contribute to BKT mastery, then move to the results view. Unanswered
   * questions are counted as incorrect but not recorded as attempts.
   */
  async function submitAssessment() {
    setSubmitting(true)
    setSubmitError(null)
    try {
      const collected: QuestionOutcome[] = []
      for (const q of questions) {
        const selected = answers[q.id] ?? null
        if (selected == null) {
          collected.push({ question: q, selectedOptionId: null, isCorrect: false, errorCategory: null })
          continue
        }
        const res = await submitAttempt({
          studentId: config.defaultStudentId,
          questionId: q.id,
          selectedOptionId: selected,
          timeSpentSeconds: timePerQuestion[q.id] ?? 0,
        })
        collected.push({
          question: q,
          selectedOptionId: selected,
          isCorrect: res.attempt.isCorrect,
          errorCategory: res.attempt.errorCategory,
        })
      }
      setOutcomes(collected)
      setPhase('results')
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : String(err))
    } finally {
      setSubmitting(false)
    }
  }

  // ---- Config phase -------------------------------------------------------
  if (phase === 'config') {
    return (
      <div className="mx-auto max-w-2xl space-y-5">
        <Card className="p-6">
          <CardHeader
            eyebrow="Diagnostic"
            title="Diagnostic Assessment"
            subtitle="Pinpoint your strengths and weaknesses across the four domains"
            icon={<ClipboardCheck className="h-4 w-4" />}
          />
          <p className="text-sm leading-relaxed text-charcoal-light">
            This assessment presents multiple-choice questions spanning Algebra,
            Advanced Mathematics, Data Analysis and Geometry &amp; Trigonometry. Your
            results estimate per-topic performance and surface likely error patterns —
            the foundation for adaptive practice.
          </p>

          <div className="mt-6">
            <p className="eyebrow mb-2.5">Assessment length</p>
            <div className="grid grid-cols-3 gap-3">
              {LENGTH_OPTIONS.map((n) => (
                <button
                  key={n}
                  onClick={() => setLength(n)}
                  className={cx(
                    'rounded-lg border p-4 text-center transition-colors',
                    length === n
                      ? 'border-accent-500 bg-accent-50 ring-1 ring-accent-200'
                      : 'border-line hover:border-ink-200 hover:bg-ink-50/50',
                  )}
                >
                  <div className="text-xl font-semibold text-charcoal tnum">{n}</div>
                  <div className="text-xs text-charcoal-muted">questions</div>
                  <div className="mt-1 text-[11px] text-charcoal-faint">
                    ≈ {Math.round((n * 75) / 60)} min
                  </div>
                </button>
              ))}
            </div>
          </div>

          <div className="mt-5 flex items-center gap-2.5 rounded-lg border border-line bg-ink-50/50 p-3 text-xs text-charcoal-muted">
            <Timer className="h-4 w-4 shrink-0 text-charcoal-faint" />
            A timer runs during the assessment. You can navigate between questions and
            change answers until you submit.
          </div>

          {isMockMode && (
            <div className="mt-4 flex items-center gap-2 text-xs text-charcoal-muted">
              <DataBadge variant="demo" />
              <span>Questions are drawn from a labelled demonstration bank.</span>
            </div>
          )}

          <Button className="mt-6 w-full" size="lg" onClick={startAssessment}>
            Start assessment
          </Button>
        </Card>
      </div>
    )
  }

  // ---- Active phase -------------------------------------------------------
  if (phase === 'active') {
    const q = questions[current]
    const answeredCount = Object.keys(answers).length

    return (
      <div className="mx-auto max-w-3xl space-y-5">
        {/* Progress + timer header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-charcoal">
              Question {current + 1} of {questions.length}
            </span>
            <Badge tone="neutral">{answeredCount} answered</Badge>
          </div>
          <div className="flex items-center gap-1.5 rounded-lg border border-line bg-white px-3 py-1.5 text-sm font-medium text-charcoal tnum">
            <Clock className="h-4 w-4 text-accent-500" />
            {mmss(elapsed)}
          </div>
        </div>

        <ProgressBar value={(current + 1) / questions.length} height={7} />

        {/* Question navigation grid */}
        <div className="flex flex-wrap gap-2">
          {questions.map((qq, i) => {
            const isAnswered = answers[qq.id] != null
            return (
              <button
                key={qq.id}
                onClick={() => setCurrent(i)}
                className={cx(
                  'h-8 w-8 rounded-md border text-xs font-medium transition-colors',
                  i === current
                    ? 'border-accent-500 bg-accent-600 text-white'
                    : isAnswered
                      ? 'border-accent-200 bg-accent-50 text-accent-700'
                      : 'border-line bg-white text-charcoal-muted hover:border-ink-200',
                )}
                aria-label={`Go to question ${i + 1}`}
              >
                {i + 1}
              </button>
            )
          })}
        </div>

        {/* Question card */}
        <Card>
          <div className="mb-4 flex items-center gap-2">
            <TopicBadge topic={q.topic} />
            <DifficultyBadge difficulty={q.difficulty} />
          </div>
          <p className="text-[17px] font-medium leading-relaxed text-charcoal">{q.prompt}</p>

          <div className="mt-5 space-y-2.5">
            {q.options.map((opt) => {
              const selected = answers[q.id] === opt.id
              return (
                <button
                  key={opt.id}
                  onClick={() => setAnswers((a) => ({ ...a, [q.id]: opt.id }))}
                  className={cx(
                    'flex w-full items-center gap-3 rounded-lg border p-3.5 text-left transition-colors',
                    selected
                      ? 'border-accent-500 bg-accent-50 ring-1 ring-accent-200'
                      : 'border-line hover:border-ink-200 hover:bg-ink-50/50',
                  )}
                >
                  <span
                    className={cx(
                      'flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-xs font-semibold uppercase',
                      selected
                        ? 'border-accent-500 bg-accent-600 text-white'
                        : 'border-ink-200 text-charcoal-muted',
                    )}
                  >
                    {opt.id}
                  </span>
                  <span className="text-sm text-charcoal">{opt.text}</span>
                </button>
              )
            })}
          </div>
        </Card>

        {/* Controls */}
        <div className="flex items-center justify-between">
          <Button
            variant="secondary"
            onClick={() => setCurrent((c) => Math.max(0, c - 1))}
            disabled={current === 0}
          >
            <ArrowLeft className="h-4 w-4" />
            Previous
          </Button>

          {current < questions.length - 1 ? (
            <Button onClick={() => setCurrent((c) => Math.min(questions.length - 1, c + 1))}>
              Next
              <ArrowRight className="h-4 w-4" />
            </Button>
          ) : (
            <Button onClick={submitAssessment} disabled={submitting}>
              {submitting ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Flag className="h-4 w-4" />
              )}
              Submit assessment
            </Button>
          )}
        </div>

        {submitError && (
          <p className="text-right text-xs text-red-600">
            Could not record your answers: {submitError}
          </p>
        )}
      </div>
    )
  }

  // ---- Results phase ------------------------------------------------------
  return (
    <DiagnosticResults
      outcomes={outcomes}
      elapsed={elapsed}
      onRetake={reset}
      onPractice={() => navigate('/practice')}
    />
  )
}

interface ResultsProps {
  outcomes: QuestionOutcome[]
  elapsed: number
  onRetake: () => void
  onPractice: () => void
}

function DiagnosticResults({
  outcomes,
  elapsed,
  onRetake,
  onPractice,
}: ResultsProps) {
  const analysis = useMemo(() => {
    const topicAgg: Record<string, { correct: number; total: number }> = {}
    const errorBreakdown: Record<ErrorCategory, number> = {
      conceptual: 0,
      calculation: 0,
      misinterpretation: 0,
      'time-pressure': 0,
    }
    let correctCount = 0
    let unclassified = 0

    for (const o of outcomes) {
      if (o.isCorrect) correctCount += 1

      const agg = topicAgg[o.question.topic] ?? { correct: 0, total: 0 }
      agg.total += 1
      if (o.isCorrect) agg.correct += 1
      topicAgg[o.question.topic] = agg

      if (!o.isCorrect) {
        if (o.errorCategory) errorBreakdown[o.errorCategory] += 1
        else unclassified += 1
      }
    }

    const topicPerformance = Object.entries(topicAgg).map(([topic, v]) => ({
      topic: topic as TopicId,
      correct: v.correct,
      total: v.total,
      accuracy: v.total ? v.correct / v.total : 0,
    }))

    const sorted = [...topicPerformance].sort((a, b) => b.accuracy - a.accuracy)
    const strengths = sorted.filter((t) => t.accuracy >= 0.7).map((t) => t.topic)
    const weaknesses = sorted
      .filter((t) => t.accuracy < 0.6)
      .map((t) => t.topic)
      .reverse()

    return {
      correctCount,
      total: outcomes.length,
      accuracy: outcomes.length ? correctCount / outcomes.length : 0,
      topicPerformance,
      strengths,
      weaknesses,
      errorBreakdown,
      unclassified,
    }
  }, [outcomes])

  const topicChart = analysis.topicPerformance.map((t) => ({
    name: topicName(t.topic),
    topic: t.topic,
    accuracy: Math.round(t.accuracy * 100),
  }))

  const errorChart = (Object.keys(analysis.errorBreakdown) as ErrorCategory[])
    .map((cat) => ({
      name: ERROR_CATEGORY_LABELS[cat],
      cat,
      value: analysis.errorBreakdown[cat],
    }))
    .filter((d) => d.value > 0)

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-2.5">
            <h2 className="heading text-xl font-semibold">Assessment results</h2>
            <DataBadge variant="live" />
          </div>
          <p className="mt-1 text-sm text-charcoal-muted tnum">
            {analysis.correctCount} of {analysis.total} correct · {mmss(elapsed)} total
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={onRetake}>
            <RotateCcw className="h-4 w-4" />
            Retake
          </Button>
          <Button onClick={onPractice}>Start adaptive practice</Button>
        </div>
      </div>

      {/* Headline + topic performance */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <Card className="flex flex-col items-center justify-center text-center">
          <div className="relative flex h-32 w-32 items-center justify-center">
            <svg className="h-32 w-32 -rotate-90" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r="52" fill="none" stroke="#edeef1" strokeWidth="11" />
              <circle
                cx="60"
                cy="60"
                r="52"
                fill="none"
                stroke="#7c3aed"
                strokeWidth="11"
                strokeLinecap="round"
                strokeDasharray={2 * Math.PI * 52}
                strokeDashoffset={2 * Math.PI * 52 * (1 - analysis.accuracy)}
              />
            </svg>
            <div className="absolute flex flex-col items-center">
              <span className="font-display text-[28px] font-semibold text-charcoal tnum">
                {pct(analysis.accuracy)}
              </span>
              <span className="text-xs text-charcoal-muted">accuracy</span>
            </div>
          </div>
          <p className="mt-4 text-sm font-medium text-charcoal">Overall accuracy</p>
          <p className="text-xs text-charcoal-muted tnum">
            {analysis.correctCount}/{analysis.total} questions correct
          </p>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader eyebrow="By topic" title="Performance by topic" subtitle="Accuracy per domain" />
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={topicChart} margin={{ top: 5, right: 5, left: -20, bottom: 0 }}>
              <XAxis dataKey="name" {...axisProps} />
              <YAxis domain={[0, 100]} {...axisProps} tickFormatter={pctTick} />
              <Tooltip
                formatter={(v) => [`${v}%`, 'Accuracy']}
                contentStyle={tooltipContentStyle}
                cursor={barCursor}
              />
              <Bar dataKey="accuracy" radius={[6, 6, 0, 0]} maxBarSize={52} isAnimationActive={false}>
                {topicChart.map((d) => (
                  <Cell key={d.topic} fill={TOPIC_COLORS[d.topic]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </Card>
      </div>

      {/* Strengths / weaknesses */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader
            eyebrow="Strengths"
            title="What's working"
            subtitle="Topics at or above 70% accuracy"
            icon={<TrendingUp className="h-4 w-4" />}
          />
          {analysis.strengths.length ? (
            <div className="flex flex-wrap gap-2">
              {analysis.strengths.map((t) => (
                <Badge key={t} tone="green">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  {topicName(t)}
                </Badge>
              ))}
            </div>
          ) : (
            <p className="text-sm text-charcoal-muted">
              No topic reached the strength threshold this time — a great place to focus.
            </p>
          )}
        </Card>

        <Card>
          <CardHeader
            eyebrow="Weaknesses"
            title="Where to focus"
            subtitle="Topics below 60% accuracy"
            icon={<TrendingDown className="h-4 w-4" />}
          />
          {analysis.weaknesses.length ? (
            <div className="flex flex-wrap gap-2">
              {analysis.weaknesses.map((t) => (
                <Badge key={t} tone="red">
                  <XCircle className="h-3.5 w-3.5" />
                  {topicName(t)}
                </Badge>
              ))}
            </div>
          ) : (
            <p className="text-sm text-charcoal-muted">
              No major weaknesses detected. Keep practising to deepen mastery.
            </p>
          )}
        </Card>
      </div>

      {/* Error categorisation */}
      <Card>
        <CardHeader
          eyebrow="Error analysis"
          title="Error categories"
          subtitle="How incorrect answers break down"
          action={<DataBadge variant="live" />}
        />
        {errorChart.length ? (
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            <ResponsiveContainer width="100%" height={180}>
              <BarChart
                layout="vertical"
                data={errorChart}
                margin={{ top: 0, right: 10, left: 10, bottom: 0 }}
              >
                <XAxis type="number" hide />
                <YAxis type="category" dataKey="name" width={120} {...axisProps} />
                <Tooltip
                  formatter={(v) => [v, 'Questions']}
                  contentStyle={tooltipContentStyle}
                  cursor={barCursor}
                />
                <Bar dataKey="value" radius={[0, 6, 6, 0]} maxBarSize={24} isAnimationActive={false}>
                  {errorChart.map((d) => (
                    <Cell key={d.cat} fill={ERROR_CATEGORY_COLORS[d.cat]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <div className="space-y-2 text-sm">
              <p className="text-xs leading-relaxed text-charcoal-muted">
                Each incorrect answer is matched to a category from authored
                distractor metadata — every wrong option in the question bank is
                tagged with the misconception it represents. This is a transparent,
                rule-based signal, not the output of a trained machine-learning model.
              </p>
              {errorChart.map((d) => (
                <div
                  key={d.cat}
                  className="flex items-center justify-between rounded-lg border border-line px-3 py-2"
                >
                  <span className="flex items-center gap-2 text-charcoal-light">
                    <span
                      className="h-2.5 w-2.5 rounded-full"
                      style={{ backgroundColor: ERROR_CATEGORY_COLORS[d.cat] }}
                    />
                    {d.name}
                  </span>
                  <span className="font-medium text-charcoal tnum">{d.value}</span>
                </div>
              ))}
              {analysis.unclassified > 0 && (
                <p className="text-[11px] text-charcoal-faint">
                  {analysis.unclassified} incorrect{' '}
                  {analysis.unclassified === 1 ? 'answer' : 'answers'} could not be
                  matched to a category.
                </p>
              )}
            </div>
          </div>
        ) : (
          <p className="text-sm text-charcoal-muted">
            {analysis.correctCount === analysis.total
              ? 'Perfect score — no errors to categorise. 🎉'
              : 'No incorrect answers could be matched to an error category.'}
          </p>
        )}
      </Card>
    </div>
  )
}
