import { useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { Activity, BarChart3, CalendarDays, Layers, Target } from 'lucide-react'
import { Card, CardHeader } from '@/components/ui/Card'
import { Badge, DifficultyBadge } from '@/components/ui/Badge'
import { DataBadge } from '@/components/ui/DataBadge'
import { ErrorState, LoadingState } from '@/components/ui/States'
import {
  axisProps,
  barCursor,
  gridProps,
  lineCursor,
  pctTick,
  tooltipContentStyle,
} from '@/components/charts/chart'
import { useAsync } from '@/hooks/useAsync'
import { getDashboard, getSessions, isMockMode } from '@/services/api'
import { config } from '@/config/env'
import {
  DIFFICULTY_COLORS,
  DIFFICULTY_LABELS,
  TOPIC_COLORS,
  topicName,
} from '@/config/topics'
import { formatDate, formatShortDate, pct } from '@/lib/format'
import type { SessionMode } from '@/types'
import { Link } from 'react-router-dom'

const MODE_LABELS: Record<SessionMode, string> = {
  sat: 'SAT simulation',
  mixed: 'Mixed test',
  topic: 'Topic test',
  'research-pre': 'Research pre-test',
  'research-post': 'Research post-test',
  diagnostic: 'Diagnostic',
  adaptive: 'Adaptive',
  conventional: 'Conventional',
}

export function Progress() {
  const dash = useAsync(() => getDashboard(config.defaultStudentId), [])
  const sessions = useAsync(() => getSessions(config.defaultStudentId), [])
  const [range, setRange] = useState<'all' | 'recent'>('all')

  if (dash.loading || sessions.loading) return <LoadingState label="Loading your progress…" />
  if (dash.error || !dash.data)
    return <ErrorState message={dash.error ?? 'No data'} onRetry={dash.reload} />
  if (sessions.error || !sessions.data)
    return <ErrorState message={sessions.error ?? 'No data'} onRetry={sessions.reload} />

  const data = dash.data
  const sessionList = sessions.data

  const accuracyPoints =
    range === 'recent' ? data.accuracyOverTime.slice(-4) : data.accuracyOverTime
  const accuracyChart = accuracyPoints.map((p) => ({
    date: formatShortDate(p.date),
    accuracy: Math.round(p.accuracy * 100),
    questions: p.questionsAnswered,
  }))

  const RADAR_LABELS: Record<string, string> = {
    algebra: 'Algebra',
    'advanced-math': 'Advanced',
    'data-analysis': 'Data',
    'geometry-trig': 'Geometry',
  }
  const radarData = data.masteryByTopic.map((m) => ({
    topic: RADAR_LABELS[m.topic] ?? topicName(m.topic),
    mastery: Math.round(m.mastery * 100),
  }))

  const difficultyChart = data.difficultyPerformance.map((d) => ({
    name: DIFFICULTY_LABELS[d.difficulty],
    difficulty: d.difficulty,
    accuracy: Math.round(d.accuracy * 100),
    attempted: d.attempted,
  }))

  const firstAcc = data.accuracyOverTime[0]?.accuracy ?? 0
  const lastAcc = data.accuracyOverTime[data.accuracyOverTime.length - 1]?.accuracy ?? 0
  const improvement = lastAcc - firstAcc

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          {isMockMode && <DataBadge variant="demo" />}
          <span className="hidden text-xs text-charcoal-muted sm:inline">
            Track accuracy, mastery and difficulty trends over time.
          </span>
        </div>
        <div className="flex rounded-lg border border-line bg-white p-0.5 text-xs font-medium">
          {(['all', 'recent'] as const).map((r) => (
            <button
              key={r}
              onClick={() => setRange(r)}
              className={
                range === r
                  ? 'rounded-md bg-accent-600 px-3 py-1.5 text-white'
                  : 'px-3 py-1.5 text-charcoal-muted hover:text-charcoal'
              }
            >
              {r === 'all' ? 'All time' : 'Recent'}
            </button>
          ))}
        </div>
      </div>

      {/* Improvement banner */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <div className="card px-4 py-3.5">
          <p className="eyebrow">Accuracy improvement</p>
          <p
            className={
              'mt-1.5 text-xl font-semibold tnum ' +
              (improvement >= 0 ? 'text-emerald-600' : 'text-red-500')
            }
          >
            {improvement >= 0 ? '+' : ''}
            {Math.round(improvement * 100)} pts
          </p>
          <p className="text-[11px] text-charcoal-faint">since first session</p>
        </div>
        <div className="card px-4 py-3.5">
          <p className="eyebrow">Sessions completed</p>
          <p className="mt-1.5 text-xl font-semibold text-charcoal tnum">{sessionList.length}</p>
          <p className="text-[11px] text-charcoal-faint">all modes</p>
        </div>
        <div className="card px-4 py-3.5">
          <p className="eyebrow">Avg. accuracy</p>
          <p className="mt-1.5 text-xl font-semibold text-charcoal tnum">{pct(data.overallAccuracy)}</p>
          <p className="text-[11px] text-charcoal-faint">across sessions</p>
        </div>
        <div className="card px-4 py-3.5">
          <p className="eyebrow">Strongest topic</p>
          <p className="mt-1.5 text-xl font-semibold text-charcoal">
            {topicName([...data.masteryByTopic].sort((a, b) => b.mastery - a.mastery)[0].topic)
              .split(' ')[0]}
          </p>
          <p className="text-[11px] text-charcoal-faint">by mastery</p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        {/* Accuracy line */}
        <Card className="lg:col-span-2">
          <CardHeader
            eyebrow="Trend"
            title="Accuracy trend"
            subtitle="Accuracy per session over time"
            icon={<Activity className="h-4 w-4" />}
          />
          <ResponsiveContainer width="100%" height={252}>
            <LineChart data={accuracyChart} margin={{ top: 5, right: 10, left: -22, bottom: 0 }}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="date" {...axisProps} />
              <YAxis domain={[0, 100]} {...axisProps} tickFormatter={pctTick} />
              <Tooltip
                formatter={(value, name) =>
                  name === 'accuracy' ? [`${value}%`, 'Accuracy'] : [value, 'Questions']
                }
                contentStyle={tooltipContentStyle}
                cursor={lineCursor}
              />
              <Line
                type="monotone"
                dataKey="accuracy"
                stroke="#7c3aed"
                strokeWidth={2.5}
                dot={{ r: 3, fill: '#7c3aed', strokeWidth: 0 }}
                activeDot={{ r: 5 }}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </Card>

        {/* Mastery radar */}
        <Card>
          <CardHeader
            eyebrow="Balance"
            title="Topic mastery"
            subtitle="Across domains"
            icon={<Target className="h-4 w-4" />}
          />
          <ResponsiveContainer width="100%" height={252}>
            <RadarChart data={radarData} outerRadius="60%" margin={{ top: 8, right: 44, bottom: 8, left: 44 }}>
              <PolarGrid stroke="#eef0f3" />
              <PolarAngleAxis dataKey="topic" tick={{ fontSize: 11, fill: '#767b86' }} />
              <Radar
                dataKey="mastery"
                stroke="#7c3aed"
                fill="#7c3aed"
                fillOpacity={0.2}
                strokeWidth={2}
                isAnimationActive={false}
              />
              <Tooltip formatter={(v) => [`${v}%`, 'Mastery']} contentStyle={tooltipContentStyle} />
            </RadarChart>
          </ResponsiveContainer>
        </Card>
      </div>

      {/* Difficulty performance */}
      <Card>
        <CardHeader
          eyebrow="Difficulty"
          title="Performance by difficulty"
          subtitle="Accuracy across easy, medium and hard questions"
          icon={<Layers className="h-4 w-4" />}
        />
        <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
          <ResponsiveContainer width="100%" height={216} className="md:col-span-2">
            <BarChart data={difficultyChart} margin={{ top: 5, right: 5, left: -22, bottom: 0 }}>
              <CartesianGrid {...gridProps} />
              <XAxis dataKey="name" {...axisProps} />
              <YAxis domain={[0, 100]} {...axisProps} tickFormatter={pctTick} />
              <Tooltip
                formatter={(v) => [`${v}%`, 'Accuracy']}
                contentStyle={tooltipContentStyle}
                cursor={barCursor}
              />
              <Bar dataKey="accuracy" radius={[6, 6, 0, 0]} maxBarSize={76} isAnimationActive={false}>
                {difficultyChart.map((d) => (
                  <Cell key={d.difficulty} fill={DIFFICULTY_COLORS[d.difficulty]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <div className="flex flex-col justify-center gap-2.5">
            {difficultyChart.map((d) => (
              <div key={d.difficulty} className="rounded-lg border border-line p-3">
                <div className="flex items-center justify-between">
                  <DifficultyBadge difficulty={d.difficulty} />
                  <span className="text-sm font-semibold text-charcoal tnum">{d.accuracy}%</span>
                </div>
                <p className="mt-1 text-xs text-charcoal-muted tnum">{d.attempted} questions attempted</p>
              </div>
            ))}
          </div>
        </div>
      </Card>

      {/* Historical sessions */}
      <Card>
        <CardHeader
          eyebrow="History"
          title="Session history"
          subtitle="Your recent practice and assessment sessions"
          icon={<CalendarDays className="h-4 w-4" />}
          action={<Badge tone="neutral">{sessionList.length} total</Badge>}
        />
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-line text-[11px] uppercase tracking-[0.06em] text-charcoal-faint">
                <th className="pb-2.5 pr-4 font-semibold">Date</th>
                <th className="pb-2.5 pr-4 font-semibold">Mode</th>
                <th className="pb-2.5 pr-4 font-semibold">Questions</th>
                <th className="pb-2.5 pr-4 font-semibold">Accuracy</th>
                <th className="pb-2.5 font-semibold">Topics</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {sessionList.length === 0 && (
                <tr>
                  <td colSpan={5} className="py-6 text-center text-sm text-charcoal-muted">
                    No practice sessions have been recorded yet. Completed sessions
                    will appear here.
                  </td>
                </tr>
              )}
              {sessionList.map((s) => (
                <tr key={s.id} className="hover:bg-ink-50/50">
                  <td className="py-3 pr-4 text-charcoal-light">{formatDate(s.startedAt)}</td>
                  <td className="py-3 pr-4">
                    <Badge tone={s.mode === 'diagnostic' ? 'accent' : 'neutral'}>
                      {s.mode === 'adaptive' || isMockMode ? MODE_LABELS[s.mode] : <Link to={`/tests?session=${s.id}`} className="underline">{MODE_LABELS[s.mode]}</Link>}
                    </Badge>
                  </td>
                  <td className="py-3 pr-4 text-charcoal-light tnum">
                    {s.correctCount}/{s.questionsAnswered}
                  </td>
                  <td className="py-3 pr-4">
                    <span
                      className={
                        'tnum ' +
                        (s.accuracy >= 0.7
                          ? 'font-medium text-emerald-600'
                          : s.accuracy >= 0.5
                            ? 'font-medium text-amber-600'
                            : 'font-medium text-red-500')
                      }
                    >
                      {pct(s.accuracy)}
                    </span>
                  </td>
                  <td className="py-3">
                    <div className="flex flex-wrap gap-1">
                      {s.topics.map((t) => (
                        <span
                          key={t}
                          className="inline-flex h-2 w-2 rounded-full"
                          style={{ backgroundColor: TOPIC_COLORS[t] }}
                          title={topicName(t)}
                        />
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <p className="flex items-center gap-1.5 text-xs text-charcoal-faint">
        <BarChart3 className="h-3.5 w-3.5" />
        {isMockMode
          ? 'Charts render from the dashboard and session endpoints; values shown are demonstration data until the backend is connected.'
          : 'Charts are computed from your recorded attempts via the dashboard and session endpoints.'}
      </p>
    </div>
  )
}
