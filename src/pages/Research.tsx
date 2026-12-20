import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  Activity,
  FlaskConical,
  GitCompareArrows,
  Microscope,
  TrendingUp,
  Users,
} from 'lucide-react'
import { Card, CardHeader } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { DataBadge } from '@/components/ui/DataBadge'
import { InfoNote } from '@/components/ui/InfoNote'
import { ErrorState, LoadingState } from '@/components/ui/States'
import {
  axisProps,
  barCursor,
  gridProps,
  legendStyle,
  lineCursor,
  pctTick,
  tooltipContentStyle,
} from '@/components/charts/chart'
import { useAsync } from '@/hooks/useAsync'
import { getResearch, isMockMode } from '@/services/api'
import { topicName } from '@/config/topics'
import { pct } from '@/lib/format'
import { ResearchTools } from '@/components/ResearchTools'
import { ModelValidation } from '@/components/ModelValidation'

const ADAPTIVE = '#7c3aed'
const CONVENTIONAL = '#94a3b8'

export function Research() {
  return <div className="space-y-8"><ModelValidation /><section aria-label="MathMind participant research"><h2 className="mb-4 text-lg font-semibold">MathMind participant research</h2><ParticipantResearch /></section></div>
}

function ParticipantResearch() {
  const { data, loading, error, reload } = useAsync(() => getResearch(), [])

  if (loading) return <LoadingState label="Loading research dashboard…" />
  if (error || !data) return <ErrorState message={error ?? 'No data'} onRetry={reload} />
  if (!isMockMode) return <ResearchTools />

  // When no study has been run the backend returns zeroed aggregates and a
  // dataStatus message. Show an honest empty state rather than charts of zeros.
  const hasStudyData = data.summary.participants > 0
  if (!hasStudyData) {
    return (
      <div className="space-y-5">
        <ResearchTools />
        <InfoNote
          icon={<Microscope className="h-4 w-4" />}
          title="Research dashboard"
          action={isMockMode ? <DataBadge variant="demo" /> : undefined}
        >
          This dashboard compares adaptive, personalised practice against conventional
          practice on mastery gains and error reduction.
        </InfoNote>
        <Card className="flex flex-col items-center justify-center gap-3 py-16 text-center">
          <span className="flex h-12 w-12 items-center justify-center rounded-xl bg-ink-50 text-charcoal-muted">
            <FlaskConical className="h-6 w-6" />
          </span>
          <div>
            <p className="text-sm font-semibold text-charcoal">No study data yet</p>
            <p className="mx-auto mt-1 max-w-md text-sm text-charcoal-muted">
              {data.dataStatus ??
                'No research participants or study results have been recorded. Cohort comparisons will appear here once a study has been run.'}
            </p>
          </div>
        </Card>
      </div>
    )
  }

  const prePost = data.prePostComparison.map((d) => ({
    name: topicName(d.topic).split(' ')[0],
    Pre: Math.round(d.pre * 100),
    Post: Math.round(d.post * 100),
  }))

  const mastery = data.masteryImprovement.map((d) => ({
    label: d.label,
    Adaptive: Math.round(d.adaptive * 100),
    Conventional: Math.round(d.conventional * 100),
  }))

  const errorReduction = data.errorReduction.map((d) => ({
    name: d.label,
    Adaptive: Math.round(d.adaptive * 100),
    Conventional: Math.round(d.conventional * 100),
  }))

  const s = data.summary

  return (
    <div className="space-y-5">
      <ResearchTools />
      {/* Methodology note */}
      <InfoNote
        icon={<Microscope className="h-4 w-4" />}
        title="Research dashboard"
        action={isMockMode ? <DataBadge variant="demo" /> : undefined}
      >
        Compares adaptive, personalised practice against conventional practice on mastery
        gains and error reduction. The study design, analysis and any findings are
        developed separately — the values shown here are{' '}
        {isMockMode ? 'synthetic placeholders' : 'live study data'} that illustrate the
        reporting interface.
      </InfoNote>

      {/* Summary stats */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <SummaryStat
          icon={<Users className="h-4 w-4" />}
          label="Participants"
          value={s.participants.toString()}
          sub={`over ${s.studyWeeks} weeks`}
          color="#2563eb"
        />
        <SummaryStat
          icon={<TrendingUp className="h-4 w-4" />}
          label="Mastery gain (adaptive)"
          value={`+${Math.round(s.avgMasteryGainAdaptive * 100)} pts`}
          sub={`vs +${Math.round(s.avgMasteryGainConventional * 100)} pts conventional`}
          color="#7c3aed"
        />
        <SummaryStat
          icon={<Activity className="h-4 w-4" />}
          label="Error reduction (adaptive)"
          value={pct(s.avgErrorReductionAdaptive)}
          sub={`vs ${pct(s.avgErrorReductionConventional)} conventional`}
          color="#0d9488"
        />
        <SummaryStat
          icon={<GitCompareArrows className="h-4 w-4" />}
          label="Relative improvement"
          value={`${Math.round(
            (s.avgMasteryGainAdaptive / Math.max(s.avgMasteryGainConventional, 0.01) - 1) * 100,
          )}%`}
          sub="adaptive vs conventional"
          color="#d97706"
        />
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {/* Pre/post */}
        <Card>
          <CardHeader
            eyebrow="Pre / post"
            title="Pre vs. post assessment"
            subtitle="Mastery by topic, start vs. end of study"
            icon={<GitCompareArrows className="h-4 w-4" />}
          />
          <ResponsiveContainer width="100%" height={236}>
            <BarChart data={prePost} margin={{ top: 5, right: 5, left: -22, bottom: 0 }}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="name" {...axisProps} />
              <YAxis domain={[0, 100]} {...axisProps} tickFormatter={pctTick} />
              <Tooltip
                formatter={(v, n) => [`${v}%`, n]}
                contentStyle={tooltipContentStyle}
                cursor={barCursor}
              />
              <Legend iconType="circle" wrapperStyle={legendStyle} />
              <Bar dataKey="Pre" fill="#cbd5e1" radius={[4, 4, 0, 0]} maxBarSize={26} isAnimationActive={false} />
              <Bar dataKey="Post" fill={ADAPTIVE} radius={[4, 4, 0, 0]} maxBarSize={26} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        {/* Mastery improvement over time */}
        <Card>
          <CardHeader
            eyebrow="Over time"
            title="Mastery improvement"
            subtitle="Adaptive vs. conventional cohorts"
            icon={<TrendingUp className="h-4 w-4" />}
          />
          <ResponsiveContainer width="100%" height={236}>
            <LineChart data={mastery} margin={{ top: 5, right: 10, left: -22, bottom: 0 }}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="label" {...axisProps} />
              <YAxis domain={[40, 80]} {...axisProps} tickFormatter={pctTick} />
              <Tooltip
                formatter={(v, n) => [`${v}%`, n]}
                contentStyle={tooltipContentStyle}
                cursor={lineCursor}
              />
              <Legend iconType="circle" wrapperStyle={legendStyle} />
              <Line
                type="monotone"
                dataKey="Adaptive"
                stroke={ADAPTIVE}
                strokeWidth={2.5}
                dot={{ r: 3 }}
                isAnimationActive={false}
              />
              <Line
                type="monotone"
                dataKey="Conventional"
                stroke={CONVENTIONAL}
                strokeWidth={2.5}
                strokeDasharray="5 4"
                dot={{ r: 3 }}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </Card>
      </div>

      {/* Error reduction */}
      <Card>
        <CardHeader
          eyebrow="Error reduction"
          title="Error reduction by category"
          subtitle="Reduction in error rate, adaptive vs. conventional"
          icon={<Activity className="h-4 w-4" />}
        />
        <ResponsiveContainer width="100%" height={236}>
          <BarChart data={errorReduction} margin={{ top: 5, right: 5, left: -22, bottom: 0 }}>
            <CartesianGrid {...gridProps} />
            <XAxis dataKey="name" {...axisProps} />
            <YAxis domain={[0, 50]} {...axisProps} tickFormatter={pctTick} />
            <Tooltip
              formatter={(v, n) => [`${v}%`, n]}
              contentStyle={tooltipContentStyle}
              cursor={barCursor}
            />
            <Legend iconType="circle" wrapperStyle={legendStyle} />
            <Bar dataKey="Adaptive" fill={ADAPTIVE} radius={[4, 4, 0, 0]} maxBarSize={38} isAnimationActive={false} />
            <Bar dataKey="Conventional" fill={CONVENTIONAL} radius={[4, 4, 0, 0]} maxBarSize={38} isAnimationActive={false} />
          </BarChart>
        </ResponsiveContainer>
      </Card>

      {/* Engagement & completion */}
      <Card>
        <CardHeader
          eyebrow="Participation"
          title="Engagement & completion"
          subtitle="Metrics per cohort"
          icon={<FlaskConical className="h-4 w-4" />}
        />
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-line text-[11px] uppercase tracking-[0.06em] text-charcoal-faint">
                <th className="pb-2.5 pr-4 font-semibold">Cohort</th>
                <th className="pb-2.5 pr-4 font-semibold">Active students</th>
                <th className="pb-2.5 pr-4 font-semibold">Sessions / week</th>
                <th className="pb-2.5 pr-4 font-semibold">Questions / session</th>
                <th className="pb-2.5 font-semibold">Completion rate</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {data.engagement.map((e) => (
                <tr key={e.cohort} className="hover:bg-ink-50/50">
                  <td className="py-3 pr-4">
                    <Badge tone={e.cohort === 'adaptive' ? 'accent' : 'neutral'}>
                      {e.cohort === 'adaptive' ? 'Adaptive' : 'Conventional'}
                    </Badge>
                  </td>
                  <td className="py-3 pr-4 text-charcoal-light tnum">{e.activeStudents}</td>
                  <td className="py-3 pr-4 text-charcoal-light tnum">{e.avgSessionsPerWeek.toFixed(1)}</td>
                  <td className="py-3 pr-4 text-charcoal-light tnum">
                    {e.avgQuestionsPerSession.toFixed(1)}
                  </td>
                  <td className="py-3">
                    <span className="font-medium text-charcoal tnum">{pct(e.completionRate)}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  )
}

function SummaryStat({
  icon,
  label,
  value,
  sub,
  color,
}: {
  icon: React.ReactNode
  label: string
  value: string
  sub: string
  color: string
}) {
  return (
    <div className="card px-4 py-3.5">
      <div className="flex items-center gap-2">
        <span
          className="flex h-6 w-6 items-center justify-center rounded-md"
          style={{ backgroundColor: `${color}14`, color }}
        >
          {icon}
        </span>
        <span className="text-xs font-medium text-charcoal-muted">{label}</span>
      </div>
      <p className="mt-2.5 text-[22px] font-semibold leading-none tracking-tight text-charcoal tnum">
        {value}
      </p>
      <p className="mt-2 text-[11px] text-charcoal-faint">{sub}</p>
    </div>
  )
}
