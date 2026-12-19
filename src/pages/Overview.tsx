import { useNavigate } from 'react-router-dom'
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  ArrowRight,
  ArrowUpRight,
  CheckCircle2,
  Flame,
  Play,
  Target,
  TrendingDown,
} from 'lucide-react'
import { Card, CardHeader } from '@/components/ui/Card'
import { StatCard } from '@/components/ui/StatCard'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { DataBadge } from '@/components/ui/DataBadge'
import { ErrorState, LoadingState } from '@/components/ui/States'
import {
  axisProps,
  gridProps,
  lineCursor,
  pctTick,
  tooltipContentStyle,
} from '@/components/charts/chart'
import { useAsync } from '@/hooks/useAsync'
import { getDashboard, isMockMode } from '@/services/api'
import { config } from '@/config/env'
import { useStudent } from '@/context/StudentContext'
import { TOPIC_COLORS, topicName } from '@/config/topics'
import { deltaPts, formatShortDate, pct } from '@/lib/format'

export function Overview() {
  const navigate = useNavigate()
  const { student } = useStudent()
  const { data, loading, error, reload } = useAsync(
    () => getDashboard(config.defaultStudentId),
    [],
  )

  if (loading) return <LoadingState label="Loading your overview…" />
  if (error || !data) return <ErrorState message={error ?? 'No data'} onRetry={reload} />

  const chartData = data.accuracyOverTime.map((p) => ({
    date: formatShortDate(p.date),
    accuracy: Math.round(p.accuracy * 100),
  }))

  const priorityTone = { high: 'red', medium: 'amber', low: 'neutral' } as const
  const firstName = student.name.split(' ')[0]

  // Accuracy trend derived from the first vs. most recent active day, so the
  // stat reflects recorded attempts rather than a hard-coded figure.
  const accPoints = data.accuracyOverTime
  const accuracyDelta =
    accPoints.length >= 2
      ? accPoints[accPoints.length - 1].accuracy - accPoints[0].accuracy
      : 0
  const accuracyTrend =
    accPoints.length >= 2
      ? `${accuracyDelta >= 0 ? '+' : ''}${Math.round(accuracyDelta * 100)} pts since first session`
      : 'Across recorded attempts'

  return (
    <div className="space-y-5">
      <button onClick={() => navigate('/tests')} className="flex w-full flex-wrap items-center justify-between gap-3 rounded-xl border border-accent-200 bg-white p-5 text-left"><span><span className="eyebrow">Ready for test day?</span><span className="mt-1 block font-semibold">Try a full SAT Maths simulation</span><span className="mt-1 block text-xs text-charcoal-muted">44 questions · two adaptive modules · detailed answer review</span></span><ArrowRight className="h-5 w-5 text-accent-600" /></button>
      {/* Welcome / continue */}
      <div className="relative overflow-hidden rounded-xl bg-accent-600 px-6 py-5 text-white">
        <div
          className="pointer-events-none absolute -right-16 -top-20 h-56 w-56 rounded-full bg-white/10 blur-2xl"
          aria-hidden
        />
        <div className="relative flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-medium uppercase tracking-[0.08em] text-accent-200">
              Welcome back
            </p>
            <h2 className="mt-1 font-display text-2xl font-semibold tracking-tight">
              {firstName}
            </h2>
            <p className="mt-1.5 max-w-lg text-sm text-accent-100">
              {data.streakDays > 0
                ? `You're on a ${data.streakDays}-day streak. Pick up where you left off with a short, focused practice session.`
                : 'Start a short, focused practice session to build a streak and sharpen your weakest topics.'}
            </p>
          </div>
          <Button
            size="lg"
            className="shrink-0 !bg-white !text-accent-700 shadow-sm hover:!bg-accent-50"
            onClick={() => navigate('/practice')}
          >
            <Play className="h-4 w-4" />
            Continue learning
          </Button>
        </div>
      </div>

      {isMockMode && (
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-charcoal-muted">
          <DataBadge variant="demo" />
          <span>
            Figures on this page are synthetic and illustrate the interface — they update
            to real values once the backend is connected.
          </span>
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <StatCard
          label="Overall mastery"
          value={pct(data.overallMastery)}
          icon={<Target className="h-3.5 w-3.5" />}
          trend="Across all topics"
        />
        <StatCard
          label="Accuracy"
          value={pct(data.overallAccuracy)}
          icon={<CheckCircle2 className="h-3.5 w-3.5" />}
          iconColor="#0d9488"
          trend={accuracyTrend}
          trendTone={accPoints.length >= 2 ? (accuracyDelta >= 0 ? 'up' : 'down') : 'neutral'}
        />
        <StatCard
          label="Questions completed"
          value={data.questionsCompleted.toLocaleString()}
          icon={<ArrowUpRight className="h-3.5 w-3.5" />}
          iconColor="#2563eb"
          trend="All recorded attempts"
        />
        <StatCard
          label="Current streak"
          value={`${data.streakDays} ${data.streakDays === 1 ? 'day' : 'days'}`}
          icon={<Flame className="h-3.5 w-3.5" />}
          iconColor="#d97706"
          trend="Consecutive active days"
        />
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-5">
        {/* Topic mastery */}
        <Card className="lg:col-span-3">
          <CardHeader
            eyebrow="Mastery"
            title="Topic mastery"
            subtitle="Estimated mastery per domain"
          />
          <div className="space-y-3.5">
            {data.masteryByTopic.map((m) => (
              <div key={m.topic}>
                <div className="mb-1.5 flex items-center justify-between">
                  <span className="text-[13px] font-medium text-charcoal">
                    {topicName(m.topic)}
                  </span>
                  <div className="flex items-center gap-2 text-xs tnum">
                    <span className="font-semibold text-charcoal">{pct(m.mastery)}</span>
                    <span className={m.delta >= 0 ? 'text-emerald-600' : 'text-red-500'}>
                      {deltaPts(m.delta)}
                    </span>
                  </div>
                </div>
                <ProgressBar value={m.mastery} color={TOPIC_COLORS[m.topic]} height={7} />
              </div>
            ))}
          </div>
        </Card>

        {/* Accuracy over time */}
        <Card className="lg:col-span-2">
          <CardHeader
            eyebrow="Trend"
            title="Accuracy over time"
            subtitle="Last 6 sessions"
          />
          <ResponsiveContainer width="100%" height={192}>
            <AreaChart data={chartData} margin={{ top: 5, right: 5, left: -22, bottom: 0 }}>
              <defs>
                <linearGradient id="accGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#7c3aed" stopOpacity={0.22} />
                  <stop offset="100%" stopColor="#7c3aed" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="date" {...axisProps} />
              <YAxis domain={[0, 100]} {...axisProps} tickFormatter={pctTick} />
              <Tooltip
                formatter={(v) => [`${v}%`, 'Accuracy']}
                contentStyle={tooltipContentStyle}
                cursor={lineCursor}
              />
              <Area
                type="monotone"
                dataKey="accuracy"
                stroke="#7c3aed"
                strokeWidth={2}
                fill="url(#accGrad)"
                dot={{ r: 2.5, fill: '#7c3aed', strokeWidth: 0 }}
                isAnimationActive={false}
              />
            </AreaChart>
          </ResponsiveContainer>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {/* Weakness indicators */}
        <Card>
          <CardHeader
            eyebrow="Focus"
            title="Weakness indicators"
            subtitle="Topics trending down or below target"
            icon={<TrendingDown className="h-4 w-4" />}
          />
          <div className="space-y-2.5">
            {data.masteryByTopic
              .filter((m) => m.mastery < 0.7 || m.delta < 0)
              .sort((a, b) => a.mastery - b.mastery)
              .map((m) => (
                <div
                  key={m.topic}
                  className="flex items-center justify-between rounded-lg border border-line px-3 py-2.5"
                >
                  <div className="flex items-center gap-2.5">
                    <span
                      className="h-8 w-1 rounded-full"
                      style={{ backgroundColor: TOPIC_COLORS[m.topic] }}
                    />
                    <div>
                      <p className="text-[13px] font-medium text-charcoal">
                        {topicName(m.topic)}
                      </p>
                      <p className="text-xs text-charcoal-muted tnum">
                        {pct(m.accuracy)} accuracy · {m.questionsAttempted} questions
                      </p>
                    </div>
                  </div>
                  <span
                    className={`text-xs font-medium tnum ${m.delta >= 0 ? 'text-emerald-600' : 'text-red-500'}`}
                  >
                    {deltaPts(m.delta)}
                  </span>
                </div>
              ))}
          </div>
        </Card>

        {/* Recommended topics */}
        <Card>
          <CardHeader
            eyebrow="For you"
            title="Recommended next"
            subtitle="Suggested focus areas"
            icon={<Target className="h-4 w-4" />}
          />
          <div className="space-y-2.5">
            {data.recommendations.map((r) => (
              <div
                key={r.id}
                className="group flex items-start justify-between gap-3 rounded-lg border border-line px-3 py-2.5"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <p className="text-[13px] font-medium text-charcoal">{r.title}</p>
                    <Badge tone={priorityTone[r.priority]}>{r.priority}</Badge>
                  </div>
                  <p className="mt-0.5 text-xs leading-relaxed text-charcoal-muted">
                    {r.reason}
                  </p>
                </div>
                <Button
                  size="sm"
                  variant="ghost"
                  className="shrink-0 px-2 text-accent-600"
                  onClick={() => navigate(`/practice?topic=${r.topic}`)}
                >
                  Practise
                  <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
                </Button>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  )
}
