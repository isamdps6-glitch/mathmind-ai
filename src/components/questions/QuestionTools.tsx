import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bookmark, Flag, Lightbulb } from 'lucide-react'
import { request, isMockMode } from '@/services/api'
import { config } from '@/config/env'
import type { Question } from '@/types'
import LESSONS from '../../../backend/data/lessons.json'

export function QuestionTools({ question }: { question: Question }) {
  const [saved, setSaved] = useState(false); const [hint, setHint] = useState(false); const [report, setReport] = useState(false)
  const [category, setCategory] = useState('answer'); const [message, setMessage] = useState(''); const [notice, setNotice] = useState(''); const [busy, setBusy] = useState(false)
  const lesson = LESSONS.find((l) => l.id === question.alignment?.skillId || l.id === question.subtopic)
  useEffect(() => {
    setSaved(false); setHint(false); setReport(false); setNotice(''); setMessage('')
    if (!isMockMode) request<{ bookmarked: boolean }>(`/api/bookmarks/${config.defaultStudentId}/${question.id}`).then((r) => setSaved(r.bookmarked)).catch(() => undefined)
  }, [question.id])
  async function bookmark() {
    setBusy(true)
    try { const result = await request<{ bookmarked: boolean }>(`/api/bookmarks/${config.defaultStudentId}/${question.id}`, { method: 'PUT', body: JSON.stringify({ active: !saved }) }); setSaved(result.bookmarked); setNotice(result.bookmarked ? 'Bookmark saved' : 'Bookmark removed') }
    catch (e) { setNotice((e as Error).message) } finally { setBusy(false) }
  }
  async function sendReport() {
    setBusy(true)
    try { await request(`/api/question-feedback/${config.defaultStudentId}`, { method: 'POST', body: JSON.stringify({ questionId: question.id, category, message }) }); setNotice('Report recorded for review. The answer key has not been changed automatically.'); setReport(false); setMessage('') }
    catch (e) { setNotice((e as Error).message) } finally { setBusy(false) }
  }
  return <div className="mt-5 border-t border-line pt-3"><div className="flex flex-wrap gap-4 text-xs"><button disabled={isMockMode || busy} aria-pressed={saved} className="flex min-h-10 items-center gap-1.5 text-accent-700 disabled:text-charcoal-faint" onClick={bookmark}><Bookmark className={saved ? 'h-4 w-4 fill-current' : 'h-4 w-4'} />{saved ? 'Bookmarked' : 'Bookmark'}</button>
    {lesson && <button className="flex min-h-10 items-center gap-1.5 text-accent-700" onClick={() => setHint(!hint)}><Lightbulb className="h-4 w-4" />{hint ? 'Hide hint' : 'Concept hint'}</button>}
    <button className="flex min-h-10 items-center gap-1.5 text-charcoal-muted" disabled={isMockMode || busy} onClick={() => setReport(!report)}><Flag className="h-4 w-4" />Report a question</button></div>
    {hint && lesson && <div className="my-3 rounded-lg bg-accent-50 p-4 text-sm"><p>{lesson.hint}</p><p className="mt-2 text-xs text-charcoal-muted">Common mistake: {lesson.commonMistakes[0]}</p><Link className="mt-3 block text-xs font-medium text-accent-700 underline" to={`/lessons?skill=${lesson.id}`}>Read the short lesson and worked example →</Link></div>}
    {report && <div className="mt-3 space-y-3 rounded-lg border border-line p-4"><label className="test-label">Issue type<select value={category} onChange={(e) => setCategory(e.target.value)}>{['answer','wording','diagram','explanation','other'].map((c) => <option key={c}>{c}</option>)}</select></label><label className="test-label">What should we check?<textarea className="min-h-24 rounded-lg border border-line p-3" minLength={5} maxLength={1000} value={message} onChange={(e) => setMessage(e.target.value)} placeholder="Describe the mathematical or wording issue. Omit personal information." /></label><button className="rounded-lg bg-accent-600 px-4 py-2 text-xs font-medium text-white disabled:opacity-50" disabled={busy || message.trim().length < 5} onClick={sendReport}>Submit report</button></div>}
    {notice && <p role="status" className="mt-2 text-xs text-charcoal-muted">{notice}</p>}</div>
}
