import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Check, Clock, Target, BookOpen, CalendarDays } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { LoadingState } from '@/components/ui/States'
import { Button } from '@/components/ui/Button'
import { ParticipantConnection } from '@/components/ParticipantConnection'
import { useAsync } from '@/hooks/useAsync'
import { getStudyPlan, saveIntroduction, type StudySettings, type StudyPreferences, type StudyPlanData } from '@/services/study'
import { isMockMode, request } from '@/services/api'
import { TOPICS } from '@/config/topics'
import { config } from '@/config/env'

type Plan = StudyPlanData & { preferences: StudyPreferences }
const emptyPreferences: StudyPreferences = { completed:false,priority:'balanced',focusTopics:[],baselineScore:null }
const strategies = [
  {id:'balanced',name:'Build a balanced routine',detail:'A mix of lessons, practice and review across your skills.'},
  {id:'foundations',name:'Understand the concepts',detail:'Spend more time learning the method before focused practice.'},
  {id:'pacing',name:'Get comfortable with timing',detail:'Include short timed tests alongside explanations and review.'},
] as const

export function Overview() {
  const {data,loading,error,reload} = useAsync(() => isMockMode ? Promise.resolve(null) : getStudyPlan(),[])
  const {data:health} = useAsync(() => isMockMode ? Promise.resolve(null) : request<{studentAuth:string}>('/api/health'),[])
  const [settings,setSettings] = useState<StudySettings>({testDate:null,goalScore:700,minutesPerDay:25,studyDays:[0,2,4,6]})
  const [preferences,setPreferences] = useState<StudyPreferences>(emptyPreferences)
  const [step,setStep] = useState(0); const [editing,setEditing] = useState(false)
  const [busy,setBusy] = useState(false); const [notice,setNotice] = useState('')
  const heading = useRef<HTMLHeadingElement>(null)
  const plan = data as Plan | null
  useEffect(() => { if (plan) { setSettings(plan.settings); setPreferences(plan.preferences ?? emptyPreferences) } },[plan])
  useEffect(() => { if (editing) heading.current?.focus() },[step,editing])
  const ready = !!plan?.preferences?.completed && !editing
  function begin() { setEditing(true); setStep(0); setNotice('') }
  async function generate() {
    setBusy(true); setNotice('')
    try { await saveIntroduction(settings,preferences); try { sessionStorage.removeItem(draftKey) } catch { /* optional draft */ } setEditing(false); reload(); setNotice('Your study plan is ready. Start with your first session below.') }
    catch(e) { setNotice((e as Error).message) } finally { setBusy(false) }
  }
  const draftKey = `mathmind.introduction.${config.defaultStudentId}`
  useEffect(() => { if (editing) { try { sessionStorage.setItem(draftKey,JSON.stringify({settings,preferences,step})) } catch { /* optional draft */ } } },[editing,settings,preferences,step,draftKey])
  function resumeDraft() {
    try { const raw=sessionStorage.getItem(draftKey); if(raw) { const draft=JSON.parse(raw); if(!Array.isArray(draft.settings?.studyDays) || !Array.isArray(draft.preferences?.focusTopics)) throw new Error('Invalid draft'); setSettings(draft.settings); setPreferences(draft.preferences); setStep(Math.min(2,Math.max(0,Number(draft.step)||0))); setEditing(true); return } } catch { /* invalid draft */ }
    begin()
  }
  if (loading) return <LoadingState label="Loading your overview…" />
  return <div className="space-y-7">
    <section className={editing ? 'hidden' : 'relative overflow-hidden rounded-2xl border border-accent-100 bg-white px-6 py-9 sm:px-10 sm:py-12'}>
      <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-accent-100/50 blur-3xl" aria-hidden="true" />
      <div className="relative max-w-2xl"><p className="eyebrow text-accent-600">YOUR SAT MATH JOURNEY</p>
        <h2 className="mt-4 font-display text-4xl font-semibold leading-tight tracking-tight text-charcoal sm:text-5xl">{ready ? 'A clear next step. Every study day.' : 'Your goal. Your pace. A clearer way to prepare.'}</h2>
        <p className="mt-5 max-w-xl text-base leading-relaxed text-charcoal-muted">{ready ? 'Your routine brings together the skills you want to strengthen, the time you have and what you learn along the way.' : 'Tell us where you are starting and what you want to improve. We’ll turn it into a practical SAT Math study plan that fits your week.'}</p>
        {!editing && <div className="mt-7 flex flex-wrap gap-3"><Button size="lg" disabled={loading || busy || !!error || isMockMode} onClick={resumeDraft}>{ready ? 'Adjust my goals' : 'Build my study plan'}<ArrowRight className="h-4 w-4" /></Button><Link className="inline-flex items-center px-2 text-sm font-medium text-accent-700 underline underline-offset-4" to={ready ? '/study' : '/tests?mode=diagnostic&count=12'}>{ready ? 'View my full plan' : 'Start with a diagnostic'}</Link></div>}
        <p className="mt-6 text-xs text-charcoal-muted">960 practice questions · 19 Math skills · lessons, explanations and spaced review</p>
      </div>
    </section>
    {error && <Card><p role="alert" className="text-sm text-red-700">We couldn’t load your plan: {error}</p><Button variant="secondary" onClick={reload}>Try again</Button></Card>}
    {health?.studentAuth==='disabled_demo_mode' && <p className="rounded-lg border border-line px-4 py-3 text-xs leading-relaxed text-charcoal-muted">Public preview · This deployment uses a shared demo profile. Use example scores and goals here.</p>}
    {isMockMode && <Card><p className="text-sm">You’re viewing a demonstration. Connect to the live site to save your study plan.</p></Card>}
    {notice && <p role="status" className="rounded-xl border border-accent-100 bg-accent-50 p-4 text-sm text-accent-800">{notice}</p>}
    {editing && <Card className="p-5 sm:p-8">
      <ol aria-label="Plan setup progress" className="mb-8 flex flex-wrap gap-4 text-xs">{['Your starting point','Your focus','Your routine'].map((label,i) => <li key={label} aria-current={step===i ? 'step' : undefined} className={i===step ? 'font-semibold text-accent-700' : 'text-charcoal-muted'}>{i<step ? '✓' : i+1} · {label}</li>)}</ol>
      <form onSubmit={e => {e.preventDefault(); if(step<2) setStep(step+1); else void generate()}}>
        <h3 ref={heading} tabIndex={-1} className="mb-2 text-2xl font-semibold outline-none">{['Where would you like to go?','What would make the biggest difference?','Make room for progress.'][step]}</h3>
        <p className="mb-6 text-sm leading-relaxed text-charcoal-muted">{['Set a Math score goal. A starting score is optional—your diagnostic and practice will provide more detail.','Choose the approach that suits you. Your plan will also respond to the skills you practise.','Choose a sustainable schedule. You can adjust it whenever your week changes.'][step]}</p>
        {step===0 && <div className="grid max-w-2xl gap-5 sm:grid-cols-2"><label className="test-label">Target Math score<input type="number" required min={200} max={800} step={10} value={settings.goalScore} onChange={e=>setSettings({...settings,goalScore:Number(e.target.value)})} /><span className="text-xs font-normal text-charcoal-muted">Your goal, not a predicted score.</span></label><label className="test-label">Current Math score (optional)<input type="number" min={200} max={800} step={10} placeholder="e.g. 580" value={preferences.baselineScore ?? ''} onChange={e=>setPreferences({...preferences,baselineScore:e.target.value ? Number(e.target.value) : null})} /><span className="text-xs font-normal text-charcoal-muted">Self-reported; leave blank if you’re unsure.</span></label><label className="test-label">Test date (optional)<input type="date" min={new Date().toLocaleDateString('en-CA')} value={settings.testDate ?? ''} onChange={e=>setSettings({...settings,testDate:e.target.value || null})} /></label></div>}
        {step===1 && <div className="space-y-6"><fieldset><legend className="mb-3 text-sm font-medium">How do you want to improve?</legend><div className="grid gap-3 md:grid-cols-3">{strategies.map(s=><label key={s.id} className={`cursor-pointer rounded-xl border p-4 ${preferences.priority===s.id ? 'border-accent-400 bg-accent-50' : 'border-line'}`}><input type="radio" className="mr-2 accent-violet-600" name="strategy" value={s.id} checked={preferences.priority===s.id} onChange={()=>setPreferences({...preferences,priority:s.id})} /><span className="text-sm font-semibold">{s.name}</span><span className="mt-2 block text-xs leading-relaxed text-charcoal-muted">{s.detail}</span></label>)}</div></fieldset><fieldset><legend className="mb-1 text-sm font-medium">Areas you want to strengthen</legend><p className="mb-3 text-xs text-charcoal-muted">Optional. Leave these blank for a balanced start.</p><div className="grid gap-3 sm:grid-cols-2">{TOPICS.map(t=><label key={t.id} className="flex cursor-pointer items-center gap-3 rounded-lg border border-line p-3 text-sm"><input type="checkbox" checked={preferences.focusTopics.includes(t.id)} onChange={e=>setPreferences({...preferences,focusTopics:e.target.checked ? [...preferences.focusTopics,t.id] : preferences.focusTopics.filter(id=>id!==t.id)})} />{t.name}</label>)}</div></fieldset></div>}
        {step===2 && <div className="max-w-2xl space-y-5"><label className="test-label">Minutes per study day<select value={settings.minutesPerDay} onChange={e=>setSettings({...settings,minutesPerDay:Number(e.target.value)})}>{[10,15,20,25,30,45,60,90,120,180].map(n=><option key={n} value={n}>{n} minutes</option>)}</select></label><fieldset><legend className="mb-3 text-sm font-medium">Which days work for you?</legend><div className="flex flex-wrap gap-2">{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].map((day,i)=><label key={day} className={`flex min-h-11 cursor-pointer items-center gap-2 rounded-lg border px-3 text-sm ${settings.studyDays.includes(i) ? 'border-accent-300 bg-accent-50' : 'border-line'}`}><input type="checkbox" checked={settings.studyDays.includes(i)} onChange={e=>setSettings({...settings,studyDays:e.target.checked ? [...settings.studyDays,i].sort() : settings.studyDays.filter(d=>d!==i)})} />{day}</label>)}</div></fieldset><p className="rounded-lg bg-ink-50 p-4 text-sm">{settings.studyDays.length} study days × {settings.minutesPerDay} minutes = <strong>{settings.studyDays.length*settings.minutesPerDay} minutes per week</strong>. Your plan will fit lessons, practice and review within this time.</p><p className="text-xs leading-relaxed text-charcoal-muted">Your starting score is a personal reference. Practice results will not be converted into an official SAT score.</p></div>}
        <div className="mt-8 flex flex-wrap items-center gap-3"><Button type="submit" disabled={busy || (step===2 && !settings.studyDays.length)}>{busy ? 'Saving your plan…' : step===2 ? 'Generate my study plan' : 'Continue'}<ArrowRight className="h-4 w-4" /></Button>{step>0 && <Button type="button" variant="secondary" disabled={busy} onClick={()=>setStep(step-1)}>Back</Button>}<button type="button" className="min-h-11 px-2 text-sm text-charcoal-muted underline" disabled={busy} onClick={()=>{setEditing(false);setNotice('Your unfinished setup is saved in this browser tab. You can return to it before generating your plan.')}}>Save for later</button></div>
      </form>
    </Card>}
    {ready && plan && <><div className="grid grid-cols-2 gap-3 lg:grid-cols-4">{[[Target,`${plan.settings.goalScore}`,'Target Math score'],[BookOpen,`${plan.preferences.baselineScore ?? '—'}`,'Starting score · self-reported'],[Clock,`${plan.settings.minutesPerDay} min`,'Per study day'],[CalendarDays,`${plan.settings.studyDays.length} days`,'Your weekly routine']].map(([Icon,value,label])=>{const MetricIcon=Icon as typeof Target; return <Card key={String(label)}><MetricIcon className="mb-3 h-5 w-5 text-accent-500" /><p className="text-2xl font-semibold">{String(value)}</p><p className="mt-1 text-xs text-charcoal-muted">{String(label)}</p></Card>})}</div><Card className="p-6"><div className="mb-5 flex items-center gap-2"><Check className="h-5 w-5 text-accent-600" /><h3 className="text-lg font-semibold">Your next study session</h3></div>{plan.days[0] ? <><p className="mb-4 text-xs text-charcoal-muted">{new Date(plan.days[0].date+'T12:00:00').toLocaleDateString(undefined,{weekday:'long',month:'short',day:'numeric'})} · {plan.days[0].plannedMinutes} minutes</p><div className="space-y-3">{plan.days[0].tasks.map((task,i)=><Link key={i} to={task.href} className="flex items-center justify-between gap-3 rounded-xl border border-line p-4 text-sm hover:border-accent-300"><span>{task.title}</span><span className="shrink-0 text-xs text-charcoal-muted">{task.minutes} min →</span></Link>)}</div></> : <p className="text-sm text-charcoal-muted">There are no study days before your selected test date. Adjust your schedule to create your next session.</p>}<p className="mt-5 text-xs leading-relaxed text-charcoal-muted">{plan.analytics.uniqueQuestions} of {plan.analytics.availableQuestions} practice questions explored · {plan.analytics.firstAttempts.answered ? `${Math.round((plan.analytics.firstAttempts.accuracy ?? 0)*100)}% first-attempt accuracy` : "Your first practice session will start your progress history."}</p><Link to="/study" className="mt-5 inline-flex items-center gap-2 text-sm font-medium text-accent-700">See the full week<ArrowRight className="h-4 w-4" /></Link></Card></>}
    {!editing && <div className="grid gap-4 md:grid-cols-3">{[[Target,'Find your starting point','Take a short diagnostic and see which skills need attention.','/tests?mode=diagnostic&count=12'],[BookOpen,'Learn, then practise','Short lessons and clear explanations help the method stick.','/lessons'],[Clock,'Turn mistakes into progress','Return to missed questions with a spaced review routine.','/review']].map(([Icon,title,detail,href])=>{const TileIcon=Icon as typeof Target; return <Link key={String(title)} to={String(href)} className="rounded-xl border border-line bg-white p-5 transition-colors hover:border-accent-300"><TileIcon className="mb-4 h-5 w-5 text-accent-600" /><h3 className="font-semibold">{String(title)}</h3><p className="mt-2 text-sm leading-relaxed text-charcoal-muted">{String(detail)}</p></Link>})}</div>}
    <p className="text-xs leading-relaxed text-charcoal-muted">Original practice aligned to the published SAT Math framework. <Link className="underline" to="/question-bank">Explore the question bank and sources</Link>.</p>
    <ParticipantConnection />
  </div>
}
