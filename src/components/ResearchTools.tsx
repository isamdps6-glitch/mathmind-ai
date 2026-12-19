import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Download, Loader2, Microscope } from 'lucide-react'
import { Card } from './ui/Card'
import { Button } from './ui/Button'
import { request, isMockMode } from '@/services/api'
import { config } from '@/config/env'
import { useAsync } from '@/hooks/useAsync'

export function ResearchTools() {
  const [consent, setConsent] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [token, setToken] = useState('')
  const [analytics, setAnalytics] = useState<{ participants: number; dataStatus: string; cohorts: { cohort: string; participants: number; completedSessions: number; pairedAssessments: number; meanPre: number | null; meanPost: number | null }[] } | null>(null)
  const { data, reload } = useAsync(() => isMockMode ? Promise.resolve({ enrolled: false }) : request<{ enrolled: boolean }>(`/api/research/consent/${config.defaultStudentId}`), [])

  async function enroll() {
    setBusy(true); setError(null)
    try { await request(`/api/research/consent/${config.defaultStudentId}`, { method: 'POST', body: JSON.stringify({ consentVersion: 'mathmind-study-v1' }) }); reload() }
    catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }

  async function download(format: 'json' | 'csv', admin = false) {
    setBusy(true); setError(null)
    try {
      const path = admin ? '/api/research-admin/export' : `/api/research/export/${config.defaultStudentId}`
      const response = await fetch(`${config.apiBaseUrl}${path}?format=${format}`, { headers: {
        ...(config.studentToken ? { 'X-Student-Token': config.studentToken } : {}), ...(admin ? { 'X-Research-Token': token } : {}),
      } })
      if (!response.ok) { const detail = await response.json(); throw new Error(detail.detail ?? 'Export failed') }
      const blob = await response.blob(); const url = URL.createObjectURL(blob)
      const link = document.createElement('a'); link.href = url; link.download = `mathmind-observed.${format}`; link.click(); URL.revokeObjectURL(url)
    } catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }

  async function loadAnalytics() {
    setBusy(true); setError(null)
    try { setAnalytics(await request('/api/research-admin/analytics', { headers: { 'X-Research-Token': token } })) }
    catch (e) { setError((e as Error).message) } finally { setBusy(false) }
  }

  return <div className="space-y-4"><Card><div className="flex items-center gap-2"><Microscope className="h-4 w-4 text-accent-600" /><h2 className="font-semibold">Research assessments & data</h2></div>
    <p className="my-3 text-sm leading-relaxed text-charcoal-muted">Fixed pre- and post-assessments each contain 20 questions, five per domain, with a 30-minute limit. They are held out of practice and do not change BKT mastery. The forms are uncalibrated; observed changes alone do not establish an adaptive-learning effect.</p>
    {!data?.enrolled ? <><label className="flex items-start gap-3 rounded-lg border border-line p-3 text-sm"><input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-1 h-4 w-4" /><span>I choose to contribute my future activity to the MathMind study under consent version mathmind-study-v1. I understand that exports contain pseudonymous activity, timing, topic and assessment records. I have the participant information and any required study approval.</span></label>
      <Button className="mt-3" disabled={!consent || busy || isMockMode} onClick={enroll}>Record research consent</Button></> : <div className="flex flex-wrap gap-3"><Link to="/tests?mode=research-pre" className="rounded-lg bg-accent-600 px-4 py-2 text-sm text-white">Fixed pre-assessment</Link><Link to="/tests?mode=research-post" className="rounded-lg border border-line px-4 py-2 text-sm">Fixed post-assessment</Link>
        <Button variant="secondary" disabled={busy} onClick={() => download('json')}><Download className="h-4 w-4" /> My JSON export</Button><Button variant="secondary" disabled={busy} onClick={() => download('csv')}>My CSV export</Button></div>}
    <p className="mt-3 text-xs text-charcoal-muted">Synthetic research files are preserved separately and are never imported into the application database. Export identifiers are keyed pseudonyms; names, emails, raw student IDs and exact timestamps are omitted.</p></Card>
    <details className="rounded-xl border border-line bg-white p-5"><summary className="cursor-pointer text-sm font-semibold">Research administrator</summary><div className="mt-4 space-y-4"><label className="test-label">Research access token<input type="password" value={token} onChange={(e) => setToken(e.target.value)} autoComplete="off" /></label>
      <div className="flex flex-wrap gap-3"><Button disabled={busy || !token || isMockMode} onClick={loadAnalytics}>Load observed analytics</Button><Button variant="secondary" disabled={busy || !token || isMockMode} onClick={() => download('csv', true)}>Export consented records</Button></div>
      {analytics && <><p className="text-xs text-charcoal-muted">{analytics.dataStatus}</p><div className="grid gap-3 sm:grid-cols-2">{analytics.cohorts.map((c) => <div key={c.cohort} className="rounded-lg border border-line p-4 text-sm"><h3 className="mb-2 font-semibold capitalize">{c.cohort}</h3><p>{c.participants} participants · {c.completedSessions} completed sessions</p><p className="mt-2">{c.pairedAssessments} paired assessments</p><p className="mt-2">Mean pre: {c.meanPre === null ? '—' : `${Math.round(c.meanPre * 100)}%`} · Mean post: {c.meanPost === null ? '—' : `${Math.round(c.meanPost * 100)}%`}</p></div>)}</div></>}
    </div></details>{busy && <Loader2 className="h-4 w-4 animate-spin" />}{error && <p role="alert" className="text-sm text-red-700">{error}</p>}</div>
}
