import { skillName } from '@/config/skills'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { CalendarDays, CheckCircle2, Clock, Target } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { ErrorState, LoadingState } from '@/components/ui/States'
import { useAsync } from '@/hooks/useAsync'
import { getStudyPlan, saveStudySettings, type StudySettings } from '@/services/study'
import { request, isMockMode } from '@/services/api'
import { config } from '@/config/env'
import { pct } from '@/lib/format'
import { ParticipantConnection } from '@/components/ParticipantConnection'

export function StudyPlan() {
  const { data, loading, error, reload } = useAsync(getStudyPlan, [])
  const [settings, setSettings] = useState<StudySettings>({ testDate: null, goalScore: 700, minutesPerDay: 25, studyDays: [0,2,4,6] })
  const [notice, setNotice] = useState(''); const [busy, setBusy] = useState(false)
  const [score, setScore] = useState(600); const [takenOn, setTakenOn] = useState(new Date().toISOString().slice(0,10))
  useEffect(() => { if (data) setSettings(data.settings) }, [data])
  async function save() {
    setBusy(true); setNotice('')
    try { await saveStudySettings(settings); reload(); setNotice('Your study preferences are saved.') } catch (e) { setNotice((e as Error).message) } finally { setBusy(false) }
  }
  async function recordScore() {
    setBusy(true); setNotice('')
    try { await request(`/api/study/${config.defaultStudentId}/official-scores`, { method: 'POST', body: JSON.stringify({ score, date: takenOn, source: 'Bluebook official practice' }) }); reload(); setNotice('Your self-reported official practice score is recorded.') } catch (e) { setNotice((e as Error).message) } finally { setBusy(false) }
  }
  if (isMockMode) return <Card><h2 className="font-semibold">Your study plan</h2><p className="my-3 text-sm">Connect to the live backend to save goals, plans and review activity.</p><ParticipantConnection /></Card>
  if (loading) return <LoadingState label="Building your study plan…" />
  if (error || !data) return <div className="space-y-4"><ParticipantConnection /><ErrorState message={error ?? 'No plan available'} onRetry={reload} /></div>
  const a = data.analytics
  return <div className="space-y-5"><div><p className="eyebrow">SAT Math · your next steps</p><h2 className="heading mt-2 text-3xl font-semibold">A plan that fits your week.</h2><p className="mt-2 max-w-2xl text-sm text-charcoal-muted">Start with evidence, practise a focused skill, and return to earlier mistakes. Your first attempts and retries stay separate.</p></div>
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">{[[a.firstAttempts.accuracy === null ? '—' : pct(a.firstAttempts.accuracy), 'First-attempt accuracy'],[a.retries.accuracy === null ? '—' : pct(a.retries.accuracy), 'Retry accuracy'],[`${a.uniqueQuestions}/${a.availableQuestions}`, 'Question coverage'],[String(data.dueReviews), 'Reviews due']].map(([v,l]) => <Card key={l}><p className="text-2xl font-semibold tnum">{v}</p><p className="mt-2 text-xs text-charcoal-muted">{l}</p></Card>)}</div>
    {data.coldStart && <Card className="border-accent-200 bg-accent-50"><h3 className="flex items-center gap-2 font-semibold"><Target className="h-4 w-4" />Build your starting picture</h3><p className="mt-2 text-sm">A short diagnostic helps us choose useful starting skills. As you practise, your plan will reflect the answers you have actually given.</p><Link className="mt-3 inline-block text-sm font-medium text-accent-700 underline" to="/tests?mode=diagnostic&count=12">Start a diagnostic →</Link></Card>}
    <div className="grid gap-5 lg:grid-cols-[1.4fr_1fr]"><Card><h3 className="mb-4 flex items-center gap-2 font-semibold"><CalendarDays className="h-4 w-4 text-accent-600" />Upcoming study days</h3>{data.days.length ? <div className="space-y-5">{data.days.map((day) => <section key={day.date}><div className="mb-2 flex justify-between text-sm font-medium"><span>{new Date(day.date + 'T12:00:00').toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' })}</span><span className="flex items-center gap-1 text-xs text-charcoal-muted"><Clock className="h-3.5 w-3.5" />{day.plannedMinutes} min</span></div><div className="space-y-2">{day.tasks.map((t,i) => <Link key={i} to={t.href} className="flex items-center justify-between gap-3 rounded-lg border border-line p-3 text-sm hover:border-accent-300"><span>{t.title}</span><span className="shrink-0 text-xs text-charcoal-muted">{t.minutes} min →</span></Link>)}</div></section>)}</div> : <p className="text-sm text-charcoal-muted">Choose available days before your test date to build a plan.</p>}
      <p className="mt-5 text-xs leading-relaxed text-charcoal-muted">{data.notice}</p><Link className="mt-4 block text-sm text-accent-700 underline" to="/tests">Optional full SAT Maths simulation · 70 min →</Link></Card>
      <Card><h3 className="mb-4 font-semibold">Your availability and goal</h3><div className="space-y-4"><label className="test-label">Test date (optional)<input type="date" value={settings.testDate ?? ''} onChange={(e) => setSettings({ ...settings, testDate: e.target.value || null })} /></label><label className="test-label">Math score goal<input type="number" min={200} max={800} step={10} value={settings.goalScore} onChange={(e) => setSettings({ ...settings, goalScore: +e.target.value })} /></label><label className="test-label">Minutes per study day<input type="number" min={10} max={180} value={settings.minutesPerDay} onChange={(e) => setSettings({ ...settings, minutesPerDay: +e.target.value })} /></label>
        <fieldset><legend className="mb-2 text-xs font-medium">Available days</legend><div className="flex flex-wrap gap-2">{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].map((d,i) => <label key={d} className="flex items-center gap-1.5 rounded-lg border border-line p-2 text-xs"><input type="checkbox" checked={settings.studyDays.includes(i)} onChange={(e) => setSettings({ ...settings, studyDays: e.target.checked ? [...settings.studyDays,i].sort() : settings.studyDays.filter((x) => x !== i) })} />{d}</label>)}</div></fieldset><Button disabled={busy || settings.studyDays.length === 0} onClick={save}>Save plan settings</Button></div></Card></div>
    <Card><h3 className="mb-4 font-semibold">Skill accuracy and pacing</h3>{a.skills.length ? <div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead><tr className="border-b border-line text-xs text-charcoal-muted"><th className="py-2 pr-4">Skill</th><th className="pr-4">First attempts</th><th className="pr-4">Retries</th><th>Avg time</th></tr></thead><tbody>{a.skills.map((s) => <tr key={s.subtopic} className="border-b border-line"><td className="py-3 pr-4 capitalize"><Link className="text-accent-700 underline" to={`/lessons?skill=${s.subtopic}`}>{skillName(s.subtopic)}</Link></td><td className="pr-4 tnum">{s.firstCorrect}/{s.firstAnswered}</td><td className="pr-4 tnum">{s.retryCorrect}/{s.retryAnswered}</td><td className="tnum">{Math.round(s.seconds / s.answered)}s</td></tr>)}</tbody></table></div> : <p className="text-sm text-charcoal-muted">Answer questions to see observed accuracy and pacing.</p>}
      {a.trend.length > 0 && <div className="mt-5"><h4 className="mb-3 text-sm font-medium">Recent first-attempt progress</h4><div className="flex flex-wrap gap-3">{a.trend.filter((d) => d.firstAnswered).slice(-7).map((d) => <div key={d.date} className="rounded-lg border border-line p-3 text-xs"><p>{d.date}</p><p className="mt-2 font-semibold">{d.firstCorrect}/{d.firstAnswered} correct</p></div>)}</div></div>}</Card>
    <Card><h3 className="font-semibold">Official practice score anchors</h3><p className="my-3 text-xs leading-relaxed text-charcoal-muted">{a.scoreNotice} These entries are self-reported and are not verified by College Board.</p><div className="flex flex-wrap items-end gap-3"><label className="test-label">Bluebook Math score<input type="number" min={200} max={800} step={10} value={score} onChange={(e) => setScore(+e.target.value)} /></label><label className="test-label">Date taken<input type="date" value={takenOn} onChange={(e) => setTakenOn(e.target.value)} /></label><Button disabled={busy} onClick={recordScore}>Record score</Button></div><div className="mt-4 flex flex-wrap gap-3">{a.officialScores.map((s,i) => <div key={i} className="flex items-center gap-2 rounded-lg border border-line p-3 text-xs"><CheckCircle2 className="h-4 w-4 text-accent-600" />{s.score} · {s.date} · self-reported</div>)}</div></Card>
    {notice && <p role="status" className="text-sm text-charcoal-muted">{notice}</p>}<ParticipantConnection /></div>
}
