import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  AlertCircle,
  ArrowRight,
  Brain,
  Lightbulb,
  PieChart as PieIcon,
  Repeat,
  TrendingDown,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { Card, CardHeader } from '@/components/ui/Card'
import { Badge, TopicBadge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { DataBadge } from '@/components/ui/DataBadge'
import { InfoNote } from '@/components/ui/InfoNote'
import { ErrorState, LoadingState } from '@/components/ui/States'
import { axisProps, barCursor, pctTick, tooltipContentStyle } from '@/components/charts/chart'
import { useAsync } from '@/hooks/useAsync'
import { getInsights, isMockMode } from '@/services/api'
import { config } from '@/config/env'
import { ERROR_CATEGORY_COLORS, TOPIC_COLORS, topicName } from '@/config/topics'
import { deltaPts, pct } from '@/lib/format'
import { ERROR_CATEGORY_LABELS, type ErrorCategory } from '@/types'
import { SkillMastery } from '@/components/SkillMastery'

export function Insights() {
  const navigate = useNavigate()
  const { data, loading, error, reload } = useAsync(
    () => getInsights(config.defaultStudentId),
    [],
  )

  if (loading) return <LoadingState label="Analysing your learning patterns…" />
  if (error || !data) return <ErrorState message={error ?? 'No data'} onRetry={reload} />

  const totalErrors = Object.values(data.errorBreakdown).reduce((a, b) => a + b, 0)
  const errorData = (Object.keys(data.errorBreakdown) as ErrorCategory[]).map((cat) => ({
    name: ERROR_CATEGORY_LABELS[cat],
    cat,
    value: data.errorBreakdown[cat],
  }))

  const trendData = data.masteryTrend.map((t) => ({
    name: topicName(t.topic).split(' ')[0],
    topic: t.topic,
    previous: Math.round(t.previous * 100),
    current: Math.round(t.current * 100),
    delta: t.current - t.previous,
  }))

  const priorityTone = { high: 'red', medium: 'amber', low: 'neutral' } as const

  return (
    <div className="space-y-5">
      <SkillMastery />
      {/* Integration note */}
      <InfoNote
        tone="accent"
        icon={<Brain className="h-4 w-4" />}
        title="How these insights are produced"
        action={isMockMode ? <DataBadge variant="demo" /> : undefined}
      >
        Mastery estimates come from Bayesian Knowledge Tracing (BKT) over your
        recorded attempts. Error categories come from authored distractor metadata —
        a transparent, rule-based signal, not a trained machine-learning classifier.
        The figures below are {isMockMode ? 'demonstration data' : 'computed from your own attempts'}.
      </InfoNote>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        {/* Error distribution */}
        <Card>
          <CardHeader
            eyebrow="Errors"
            title="Error distribution"
            subtitle={`${totalErrors} categorised ${totalErrors === 1 ? 'error' : 'errors'}`}
            icon={<PieIcon className="h-4 w-4" />}
          />
          {totalErrors === 0 ? (
            <p className="py-10 text-center text-sm text-charcoal-muted">
              No categorised errors yet. Answer practice questions to surface error
              patterns here.
            </p>
          ) : (
          <>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={errorData}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                innerRadius={52}
                outerRadius={78}
                paddingAngle={2}
                isAnimationActive={false}
              >
                {errorData.map((d) => (
                  <Cell key={d.cat} fill={ERROR_CATEGORY_COLORS[d.cat]} />
                ))}
              </Pie>
              <Tooltip formatter={(v, n) => [v, n]} contentStyle={tooltipContentStyle} />
            </PieChart>
          </ResponsiveContainer>
          <div className="mt-2 space-y-1.5">
            {errorData.map((d) => (
              <div key={d.cat} className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-2 text-charcoal-light">
                  <span
                    className="h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: ERROR_CATEGORY_COLORS[d.cat] }}
                  />
                  {d.name}
                </span>
                <span className="font-medium text-charcoal tnum">
                  {d.value} · {totalErrors ? pct(d.value / totalErrors) : '0%'}
                </span>
              </div>
            ))}
          </div>
          </>
          )}
        </Card>

        {/* Mastery changes */}
        <Card className="lg:col-span-2">
          <CardHeader
            eyebrow="Mastery shift"
            title="Change in estimated mastery"
            subtitle="Previous vs. current estimate per topic"
            icon={<TrendingDown className="h-4 w-4" />}
          />
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={trendData} margin={{ top: 5, right: 5, left: -22, bottom: 0 }}>
              <XAxis dataKey="name" {...axisProps} />
              <YAxis domain={[0, 100]} {...axisProps} tickFormatter={pctTick} />
              <Tooltip
                formatter={(value, name) => [
                  `${value}%`,
                  name === 'previous' ? 'Previous' : 'Current',
                ]}
                contentStyle={tooltipContentStyle}
                cursor={barCursor}
              />
              <Bar dataKey="previous" fill="#dedbd4" radius={[4, 4, 0, 0]} maxBarSize={26} isAnimationActive={false} />
              <Bar dataKey="current" fill="#7c3aed" radius={[4, 4, 0, 0]} maxBarSize={26} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
          <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
            {trendData.map((t) => (
              <div key={t.topic} className="rounded-lg border border-line p-2.5 text-center">
                <p className="text-xs text-charcoal-muted">{t.name}</p>
                <p
                  className={`text-sm font-semibold tnum ${t.delta >= 0 ? 'text-emerald-600' : 'text-red-500'}`}
                >
                  {deltaPts(t.delta)}
                </p>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {/* Recurring misconceptions */}
        <Card>
          <CardHeader
            eyebrow="Patterns"
            title="Recurring misconceptions"
            subtitle="Detected across your attempts"
            icon={<Repeat className="h-4 w-4" />}
          />
          <div className="space-y-2.5">
            {data.misconceptions.length === 0 && (
              <p className="py-6 text-center text-sm text-charcoal-muted">
                No recurring misconceptions detected yet.
              </p>
            )}
            {data.misconceptions.map((m) => (
              <div key={m.id} className="rounded-lg border border-line p-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <TopicBadge topic={m.topic} />
                    <span className="text-xs text-charcoal-muted">
                      {ERROR_CATEGORY_LABELS[m.errorCategory]}
                    </span>
                  </div>
                  <span className="flex items-center gap-1 text-xs font-medium text-charcoal-muted tnum">
                    <AlertCircle className="h-3.5 w-3.5" />
                    {m.occurrences}×
                  </span>
                </div>
                <p className="mt-2 text-[13px] leading-relaxed text-charcoal-light">
                  {m.description}
                </p>
              </div>
            ))}
          </div>
        </Card>

        {/* Weakest topics */}
        <Card>
          <CardHeader
            eyebrow="Focus"
            title="Weakest topics"
            subtitle="Lowest estimated mastery"
            icon={<TrendingDown className="h-4 w-4" />}
          />
          <div className="space-y-4">
            {data.weakestTopics.map((m) => (
              <div key={m.topic}>
                <div className="mb-1.5 flex items-center justify-between">
                  <span className="text-[13px] font-medium text-charcoal">{topicName(m.topic)}</span>
                  <span className="text-xs font-semibold text-charcoal tnum">{pct(m.mastery)}</span>
                </div>
                <ProgressBar value={m.mastery} color={TOPIC_COLORS[m.topic]} height={7} />
                <div className="mt-1 flex items-center justify-between text-[11px] text-charcoal-muted tnum">
                  <span>{m.questionsAttempted} questions · {pct(m.accuracy)} accuracy</span>
                  <span>evidence {pct(m.confidence)}</span>
                </div>
              </div>
            ))}
          </div>
          <Button
            variant="secondary"
            className="mt-5 w-full"
            onClick={() => navigate(`/practice?topic=${data.weakestTopics[0]?.topic ?? ''}`)}
          >
            Practise weakest topic
            <ArrowRight className="h-4 w-4" />
          </Button>
        </Card>
      </div>

      {/* Personalised recommendations */}
      <Card>
        <CardHeader
          eyebrow="Next steps"
          title="Personalised recommendations"
          subtitle="Suggested based on your patterns"
          icon={<Lightbulb className="h-4 w-4" />}
        />
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          {data.recommendations.map((r) => (
            <div key={r.id} className="flex flex-col rounded-lg border border-line p-4">
              <div className="flex items-center justify-between">
                <TopicBadge topic={r.topic} />
                <Badge tone={priorityTone[r.priority]}>{r.priority}</Badge>
              </div>
              <p className="mt-2.5 text-sm font-medium text-charcoal">{r.title}</p>
              <p className="mt-1 flex-1 text-xs leading-relaxed text-charcoal-muted">{r.reason}</p>
              <Button
                size="sm"
                variant="ghost"
                className="mt-3 self-start px-0 text-accent-600"
                onClick={() => navigate(`/practice?topic=${r.topic}`)}
              >
                Start practice
                <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}
