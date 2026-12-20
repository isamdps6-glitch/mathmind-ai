import { skillName } from '@/config/skills'
import { NumericAnswer } from '@/components/questions/NumericAnswer'
import { QuestionStimulus } from '@/components/questions/QuestionStimulus'
import { QuestionSource } from '@/components/questions/QuestionSource'
import { DesmosCalculator } from '@/components/questions/DesmosCalculator'
import { validNumeric } from '@/lib/numeric'
import { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ArrowLeft, ArrowRight, CheckCircle2, Clock, Flag, Loader2, Play, RotateCcw } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { TopicBadge, DifficultyBadge } from '@/components/ui/Badge'
import { MathText } from '@/components/ui/MathText'
import { config } from '@/config/env'
import { TOPICS, topicName } from '@/config/topics'
import { cx, mmss, pct } from '@/lib/format'
import { ApiError, isMockMode } from '@/services/api'
import { loadTest, saveTest, startTest, type TestConfig, type TestMode, type TestResult, type TestSession } from '@/services/tests'
import type { TopicId } from '@/types'
import { request } from '@/services/api'
import type { Skill } from '@/components/SkillMastery'

const MODES: { id: TestMode; title: string; detail: string }[] = [
  { id: 'sat', title: 'SAT Maths simulation', detail: '44 questions · 70 minutes · two adaptive modules' },
  { id: 'mixed', title: 'Mixed practice test', detail: 'A varied selection across all four domains' },
  { id: 'topic', title: 'Topic test', detail: 'Focus on one domain or a specific skill' },
  { id: 'diagnostic', title: 'Diagnostic assessment', detail: 'Find strengths and choose your next steps' },
]

export function Tests({ diagnostic = false }: { diagnostic?: boolean }) {
  const STORAGE = `mathmind.active-test.${config.defaultStudentId}`
  const [params,setParams] = useSearchParams()
  const requested = params.get('mode')
  const requestedSession = params.get('session')
  const researchMode = requested === 'research-pre' || requested === 'research-post' ? requested : null
  const initialMode = researchMode ?? MODES.find((m) => m.id === requested)?.id ?? (diagnostic ? 'diagnostic' : 'sat')
  const initialCount = Math.max(5, Math.min(44, Number(params.get('count')) || 12))
  const initialTopic = TOPICS.find(t=>t.id===params.get('topic'))?.id
  const [settings, setSettings] = useState<TestConfig>({ mode: initialMode, count: initialCount, timed: params.get('timed')==='1', durationSeconds: Math.max(60,Math.min(7200,Number(params.get('seconds')) || 1140)), topic:initialTopic, subtopic:params.get('subtopic') || undefined })
  const [session, setSession] = useState<TestSession | null>(null)
  const [answers, setAnswers] = useState<TestSession['answers']>({})
  const [current, setCurrent] = useState(0)
  const [flags, setFlags] = useState<Record<string, boolean>>({})
  const [busy, setBusy] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [saved, setSaved] = useState('Answers save automatically')
  const [remaining, setRemaining] = useState<number | null>(null)
  const [confirm, setConfirm] = useState(false)
  const [moduleNotice, setModuleNotice] = useState(false)
  const [skills, setSkills] = useState<Skill[]>([])
  const times = useRef<Record<string, number>>({})
  const queue = useRef<Promise<unknown>>(Promise.resolve())
  const lock = useRef(false)
  const offset = useRef(0)
  const active = useRef<TestSession | null>(null)
  active.current = session

  function adopt(next: TestSession) {
    const changed = active.current && next.moduleIndex !== active.current.moduleIndex
    setSession(next); setAnswers(next.answers); times.current = next.times
    offset.current = Date.parse(next.serverNow) - Date.now()
    setCurrent(0); setConfirm(false)
    try { setFlags(JSON.parse(localStorage.getItem(`mathmind.flags.${next.id}.${next.moduleIndex}`) || '{}')) } catch { setFlags({}) }
    if (changed) setModuleNotice(true)
    if (next.status==='completed') localStorage.removeItem(STORAGE)
    else localStorage.setItem(STORAGE, next.id)
    setRemaining(next.deadline ? Math.max(0, Math.ceil((Date.parse(next.deadline) - Date.parse(next.serverNow)) / 1000)) : null)
  }

  useEffect(() => {
    let live = true
    const id = requestedSession || (!requested ? localStorage.getItem(STORAGE) : null)
    if (!id || isMockMode) { setLoading(false); return }
    if (active.current?.id===id) { setLoading(false); return }
    loadTest(id).then((s) => { if (live && (!researchMode || s.mode === researchMode)) adopt(s) }).catch((e: Error) => {
      if (!live) return
      if (e instanceof ApiError && e.status===404) {
        localStorage.removeItem(STORAGE)
        if (requestedSession) setError('This test is no longer available for this participant. You can start a new test below.')
      } else setError(`Could not resume your saved test: ${e.message}. Your saved session has been kept; try again when connected.`)
    }).finally(() => { if (live) setLoading(false) })
    return () => { live = false }
  }, [researchMode, requestedSession, requested])

  useEffect(() => {
    if (!isMockMode) request<Skill[]>(`/api/skills/${config.defaultStudentId}`).then(setSkills).catch(() => undefined)
  }, [])

  useEffect(() => {
    if (!session || session.status !== 'active') return
    const qid = session.questions[current]?.id
    let previous = Date.now()
    const timer = window.setInterval(() => {
      const stamp = Date.now()
      if (qid && document.visibilityState === 'visible') times.current[qid] = (times.current[qid] ?? 0) + Math.round((stamp - previous) / 1000)
      previous = stamp
      if (session.deadline) setRemaining(Math.max(0, Math.ceil((Date.parse(session.deadline) - stamp - offset.current) / 1000)))
    }, 1000)
    return () => window.clearInterval(timer)
  }, [session?.id, session?.moduleIndex, session?.status, current])

  useEffect(() => {
    if (remaining === 0 && session?.status === 'active' && !lock.current) void finish(true)
  }, [remaining, session?.status])

  // Save periodically as well as on every answer; timing survives refreshes.
  useEffect(() => {
    if (!session || session.status !== 'active') return
    const timer = window.setInterval(() => persist(answers), 10000)
    return () => window.clearInterval(timer)
  }, [session, answers])

  function cleanAnswers(values: TestSession['answers']) {
    return Object.fromEntries(Object.entries(values).map(([id, value]) => [id,
      session?.questions.find((q) => q.id === id)?.responseType === 'student-produced' && value && !validNumeric(value) ? null : value || null]))
  }

  function persist(nextAnswers: TestSession['answers']) {
    if (!session || lock.current) return
    const snapshot = { ...times.current }
    setSaved('Saving…')
    queue.current = queue.current.catch(() => undefined).then(() => saveTest(session, cleanAnswers(nextAnswers), snapshot)).then((next) => {
      if (next.moduleIndex !== session.moduleIndex || next.status !== 'active') adopt(next)
      setSaved('All answers saved')
    }).catch((e: Error) => { setSaved('Save failed — retry submission when connected'); setError(e.message) })
  }

  async function begin() {
    setBusy(true); setError(null)
    try { const next=await startTest(settings); adopt(next); setParams({session:next.id},{replace:true}) } catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }

  async function finish(expired = false) {
    if (!session || lock.current) return
    const invalid = session.questions.findIndex((q) => q.responseType === 'student-produced' && answers[q.id] && !validNumeric(answers[q.id] || ''))
    if (invalid >= 0 && !expired) { setCurrent(invalid); setError('Correct the invalid numeric entry, or clear it before submitting.'); return }
    lock.current = true; setBusy(true); setError(null)
    try {
      await queue.current
      adopt(await saveTest(session, cleanAnswers(answers), { ...times.current }, true))
      setSaved(expired ? 'Module time ended; saved answers were submitted' : 'Module submitted')
    } catch (e) { setError((e as Error).message) } finally { lock.current = false; setBusy(false) }
  }

  function reset() {
    localStorage.removeItem(STORAGE); setSession(null); setAnswers({}); times.current = {}; setRemaining(null); setConfirm(false); setError(null)
    if (settings.mode.startsWith('research-')) setSettings({mode:'sat',count:12,timed:false,durationSeconds:1140})
    setParams({},{replace:true})
  }

  if (loading) return <div className="flex items-center gap-3 p-6"><Loader2 className="h-5 w-5 animate-spin" /> Restoring your test…</div>
  if (session?.status === 'completed' && session.result) return <TestResults result={session.result} onReset={reset} />

  if (!session) return <div className="mx-auto max-w-4xl space-y-6">
    <div><p className="eyebrow">Your next challenge</p><h2 className="heading mt-2 text-3xl font-semibold">Build confidence, one test at a time.</h2>
      <p className="mt-3 text-sm text-charcoal-muted">Original SAT-style maths. Clear explanations. A plan for what comes next.</p></div>
    {researchMode ? <Card><h3 className="font-semibold">Fixed research {researchMode === 'research-pre' ? 'pre-assessment' : 'post-assessment'}</h3>
      <p className="mt-2 text-sm text-charcoal-muted">20 fixed questions · 30 minutes. Complete this independently. These results do not update practice mastery.</p></Card> :
      <div className="grid gap-3 sm:grid-cols-2">{MODES.map((m) => <button key={m.id} aria-pressed={settings.mode === m.id}
        onClick={() => setSettings({ ...settings, mode: m.id, topic: undefined, subtopic: undefined })}
        className={cx('rounded-xl border bg-white p-5 text-left transition', settings.mode === m.id ? 'border-accent-500 ring-2 ring-accent-100' : 'border-line hover:border-accent-200')}>
        <p className="font-semibold">{m.title}</p><p className="mt-2 text-xs leading-relaxed text-charcoal-muted">{m.detail}</p></button>)}</div>}
    <Card className="space-y-5">
      {settings.mode === 'sat' ? <div className="grid gap-4 text-sm sm:grid-cols-3"><div><strong>Two modules</strong><p className="mt-1 text-charcoal-muted">22 questions and 35 minutes each.</p></div>
        <div><strong>Adapts after module 1</strong><p className="mt-1 text-charcoal-muted">The second module responds to your performance.</p></div>
        <div><strong>Make it yours</strong><p className="mt-1 text-charcoal-muted">Review and change answers within each module.</p></div></div> : !researchMode &&
        <div className="grid gap-4 sm:grid-cols-2">
          {settings.mode === 'topic' && <><label className="test-label">Domain<select value={settings.topic ?? ''} onChange={(e) => setSettings({ ...settings, topic: e.target.value as TopicId, subtopic: undefined })}>
            <option value="" disabled>Select a domain</option>{TOPICS.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}</select></label>
            <label className="test-label">Subtopic (optional)<select value={settings.subtopic ?? ''} onChange={(e) => setSettings({ ...settings, subtopic: e.target.value || undefined })}><option value="">All skills in this domain</option>{skills.filter((s) => s.topic === settings.topic).map((s) => <option key={s.subtopic} value={s.subtopic}>{skillName(s.subtopic)}</option>)}</select></label></>}
          <label className="test-label">Questions<select value={settings.count} onChange={(e) => setSettings({ ...settings, count: +e.target.value })}>{[...new Set([5, 10, 12, 20, 30, 44, settings.count])].sort((a,b)=>a-b).map((n) => <option key={n}>{n}</option>)}</select></label>
          <label className="test-label">Timing<select value={settings.timed ? 'timed' : 'untimed'} onChange={(e) => setSettings({ ...settings, timed: e.target.value === 'timed' })}><option value="untimed">Untimed — work at your pace</option><option value="timed">Timed challenge</option></select></label>
          {settings.timed && <label className="test-label">Minutes<input type="number" min="1" max="120" value={settings.durationSeconds / 60} onChange={(e) => setSettings({ ...settings, durationSeconds: +e.target.value * 60 })} /></label>}
        </div>}
      <p className="text-xs leading-relaxed text-charcoal-muted">MathMind simulations use an illustrative routing rule (14 of 22 correct for the harder module). They are independent practice material; results are not official SAT scores.</p>
      {isMockMode && <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-800">Persistent tests need the live backend. Adaptive practice remains available with demonstration questions.</p>}
      {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
      <Button size="lg" onClick={begin} disabled={busy || isMockMode || (settings.mode === 'topic' && !settings.topic)}>{busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />} Start test</Button>
    </Card>
  </div>

  const q = session.questions[current]
  if (!q) return <p role="alert">No question is available. Reload to resume your saved session.</p>
  const answered = Object.values(answers).filter((a) => a != null).length
  return <div className="mx-auto max-w-4xl space-y-5">
    <div className="flex justify-end"><DesmosCalculator /></div>
    <div className="flex flex-wrap items-center justify-between gap-3"><div><p className="eyebrow">{session.mode === 'sat' ? 'SAT Maths simulation' : session.mode.replace('-', ' ')}</p>
      <h2 className="mt-1 font-semibold">Module {session.moduleIndex + 1} of {session.moduleCount} <span className="ml-2 text-sm font-normal text-charcoal-muted">{answered}/{session.questions.length} answered</span></h2></div>
      <div className={cx('flex items-center gap-2 rounded-lg border bg-white px-4 py-2 font-semibold tnum', remaining !== null && remaining < 300 && 'border-red-200 text-red-700')} aria-label="Time remaining"><Clock className="h-4 w-4" />{remaining === null ? 'Untimed' : mmss(remaining)}</div></div>
    {moduleNotice && <div role="status" className="rounded-xl border border-accent-200 bg-accent-50 p-4 text-sm">Module 1 is complete. Your second module is ready, with a new 35-minute timer.<button className="ml-3 underline" onClick={() => setModuleNotice(false)}>Dismiss</button></div>}
    <div className="flex flex-wrap gap-2" aria-label="Question navigation">{session.questions.map((item, i) => <button key={item.id} onClick={() => setCurrent(i)} aria-current={i === current ? 'step' : undefined}
      aria-label={`Question ${i + 1}${answers[item.id] ? ', answered' : ', unanswered'}${flags[item.id] ? ', flagged' : ''}`}
      className={cx('relative h-10 w-10 rounded-lg border text-sm', i === current ? 'border-accent-600 bg-accent-600 text-white' : answers[item.id] ? 'border-accent-200 bg-accent-50' : 'border-line bg-white')}>
      {i + 1}{flags[item.id] && <span className="absolute -right-1 -top-1 h-2 w-2 rounded-full bg-amber-500" />}</button>)}</div>
    <Card className="p-5 sm:p-8"><div className="mb-6 flex flex-wrap items-center justify-between gap-3"><div className="flex gap-2"><TopicBadge topic={q.topic} /><DifficultyBadge difficulty={q.difficulty} /></div>
      <button className="flex min-h-10 items-center gap-2 text-xs" aria-pressed={!!flags[q.id]} onClick={() => { const next = { ...flags, [q.id]: !flags[q.id] }; setFlags(next); localStorage.setItem(`mathmind.flags.${session.id}.${session.moduleIndex}`, JSON.stringify(next)) }}><Flag className={cx('h-4 w-4', flags[q.id] && 'fill-amber-400 text-amber-600')} /> {flags[q.id] ? 'Flagged for review' : 'Mark for review'}</button></div>
      <p className="text-lg font-medium leading-loose"><MathText>{q.prompt}</MathText></p>
      <QuestionStimulus stimulus={q.stimulus} />
      {q.responseType === 'student-produced' ? <NumericAnswer value={answers[q.id] ?? ''} disabled={busy} onChange={(value) => { const next = { ...answers, [q.id]: value }; setAnswers(next); setError(null); persist(next) }} /> : <fieldset className="mt-6 space-y-3"><legend className="sr-only">Choose an answer</legend>{q.options.map((o) => <label key={o.id} className={cx('flex cursor-pointer items-center gap-4 rounded-xl border p-4 transition', answers[q.id] === o.id ? 'border-accent-500 bg-accent-50 ring-1 ring-accent-200' : 'border-line hover:bg-ink-50')}>
        <input type="radio" name={q.id} value={o.id} checked={answers[q.id] === o.id} disabled={busy} onChange={() => { const next = { ...answers, [q.id]: o.id }; setAnswers(next); setError(null); persist(next) }} className="h-4 w-4 accent-violet-600" />
        <span className="text-xs font-semibold uppercase text-charcoal-muted">{o.id}</span><MathText>{o.text}</MathText></label>)}</fieldset>}
      <QuestionSource question={q} />
      {answers[q.id] && <button className="mt-4 min-h-10 text-xs text-charcoal-muted underline" onClick={() => { const next = { ...answers, [q.id]: null }; setAnswers(next); persist(next) }}>Clear answer</button>}
    </Card>
    <div className="flex flex-wrap justify-between gap-3"><Button variant="secondary" disabled={current === 0 || busy} onClick={() => setCurrent(current - 1)}><ArrowLeft className="h-4 w-4" /> Previous</Button>
      <div className="flex gap-2"><Button variant="secondary" disabled={busy} onClick={() => setConfirm(true)}>Finish module</Button>{current < session.questions.length - 1 && <Button disabled={busy} onClick={() => setCurrent(current + 1)}>Next <ArrowRight className="h-4 w-4" /></Button>}</div></div>
    {confirm && <Card><h3 className="font-semibold">Submit module {session.moduleIndex + 1}?</h3><p className="my-3 text-sm text-charcoal-muted">{session.questions.length - answered} unanswered · {Object.values(flags).filter(Boolean).length} flagged. Submitted modules cannot be revisited.</p>
      <div className="flex flex-wrap gap-3"><Button disabled={busy} onClick={() => void finish()}>{busy && <Loader2 className="h-4 w-4 animate-spin" />} Submit module</Button><Button variant="secondary" disabled={busy} onClick={() => setConfirm(false)}>Keep reviewing</Button></div></Card>}
    <p role="status" className="text-xs text-charcoal-muted">{saved}</p>
    {error && <div role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-800">{error} <button className="underline" onClick={() => persist(answers)}>Retry saving</button></div>}
  </div>
}

function TestResults({ result, onReset }: { result: TestResult; onReset: () => void }) {
  const [filter, setFilter] = useState('all')
  return <div className="mx-auto max-w-4xl space-y-5"><div className="flex flex-wrap items-center justify-between gap-3"><div><p className="eyebrow">Test complete</p><h2 className="heading mt-1 text-3xl font-semibold">Every answer is a next step.</h2></div><Button variant="secondary" onClick={onReset}><RotateCcw className="h-4 w-4" /> New test</Button></div>
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">{[[pct(result.accuracy), 'Accuracy'], [`${result.correctCount}/${result.totalQuestions}`, 'Correct'], [mmss(Math.round(result.totalTimeSeconds)), 'Time taken'], [String(result.totalQuestions - result.answeredCount), 'Unanswered']].map(([value, label]) => <Card key={label}><p className="text-2xl font-semibold tnum">{value}</p><p className="mt-1 text-xs text-charcoal-muted">{label}</p></Card>)}</div>
    <p className="text-xs text-charcoal-muted">{result.scoreNotice}</p>
    <div className="grid gap-4 sm:grid-cols-2"><Card><h3 className="mb-4 font-semibold">Performance by domain</h3>{Object.entries(result.topicPerformance).map(([topic, v]) => <div key={topic} className="mb-4"><div className="mb-2 flex justify-between text-sm"><span>{topicName(topic as TopicId)}</span><span>{v.correct}/{v.total}</span></div><div className="h-2 overflow-hidden rounded-full bg-ink-50"><div className="h-full rounded-full bg-accent-500" style={{ width: `${100 * v.correct / v.total}%` }} /></div></div>)}</Card>
      <Card><h3 className="mb-4 font-semibold">Your next steps</h3>{result.recommendations.length ? result.recommendations.map((r) => <div key={r.subtopic} className="mb-4"><p className="text-sm font-medium">{r.title}</p><p className="my-1 text-xs leading-relaxed text-charcoal-muted">{r.reason}</p><Link className="text-xs font-medium text-accent-700 underline" to={`/practice?subtopic=${encodeURIComponent(r.subtopic)}`}>Practise this skill →</Link></div>) : <p className="text-sm text-charcoal-muted">Strong work across these skills. Try another varied test to gather more evidence.</p>}</Card></div>
    <Card><h3 className="mb-4 font-semibold">Skill breakdown</h3><div className="grid gap-3 sm:grid-cols-2">{Object.entries(result.subtopicPerformance).map(([skill, v]) => <div key={skill} className="flex justify-between gap-2 text-sm"><span className="capitalize">{skillName(skill)}</span><span className="tnum">{v.correct}/{v.total}</span></div>)}</div></Card>
    <div className="flex flex-wrap items-center justify-between gap-3"><h3 className="text-lg font-semibold">Answer review</h3><label className="test-label"><span className="sr-only">Filter answers</span><select value={filter} onChange={(e) => setFilter(e.target.value)}><option value="all">All answers</option><option value="incorrect">Incorrect and unanswered</option><option value="correct">Correct only</option></select></label></div>
    {result.outcomes.filter((o) => filter === 'all' || (filter === 'correct' ? o.isCorrect : !o.isCorrect)).map((o) => <details key={o.question.id} className="rounded-xl border border-line bg-white p-5"><summary className="cursor-pointer text-sm font-medium leading-relaxed"><span className={cx('mr-3', o.isCorrect ? 'text-green-700' : 'text-red-700')}>{o.isCorrect ? 'Correct' : o.selectedOptionId ? 'Incorrect' : 'Unanswered'}</span><MathText>{o.question.prompt}</MathText></summary>
      <div className="mt-5 space-y-3 text-sm"><QuestionStimulus stimulus={o.question.stimulus} />{o.question.responseType === 'student-produced' && <p className="rounded-lg bg-ink-50 p-3">Your entry: {o.selectedOptionId ?? 'Unanswered'} · Correct answer: <strong>{o.question.correctOptionId}</strong></p>}{o.question.options.map((option) => <p key={option.id} className={cx('rounded-lg p-3', option.id === o.question.correctOptionId ? 'bg-green-50 text-green-800' : option.id === o.selectedOptionId ? 'bg-red-50 text-red-800' : 'bg-ink-50')}><strong className="mr-3 uppercase">{option.id}</strong><MathText>{option.text}</MathText>{option.id === o.question.correctOptionId && <CheckCircle2 className="ml-2 inline h-4 w-4" />}</p>)}
        <p className="pt-2 font-semibold">Step-by-step explanation</p><ol className="list-decimal space-y-2 pl-5">{o.question.explanationSteps.map((step, i) => <li key={i}><MathText>{step}</MathText></li>)}</ol><QuestionSource question={o.question} /><p className="text-xs text-charcoal-muted">{o.timeSpentSeconds}s on this question{o.errorCategory ? ` · Authored distractor signal: ${o.errorCategory}` : ''}</p></div></details>)}
  </div>
}
