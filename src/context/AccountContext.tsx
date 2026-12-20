import { createContext, useContext, useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { LockKeyhole, ArrowRight, ShieldCheck } from 'lucide-react'
import { config } from '@/config/env'
import { request } from '@/services/api'
import { Button } from '@/components/ui/Button'
import type { Student } from '@/types'

type Account = { student: Student; participant?: boolean; expiresAt?: number; token?: string }
type Access = { account: Account | null; signOut: (all?: boolean) => Promise<void> }
const Context = createContext<Access>({ account: null, signOut: async () => undefined })
export const useAccount = () => useContext(Context)

function clearSession() {
  sessionStorage.removeItem('mathmind.participant.id')
  sessionStorage.removeItem('mathmind.participant.token')
}

export function AccountGate({ children }: { children: ReactNode }) {
  const [account, setAccount] = useState<Account | null>(null)
  const [loading, setLoading] = useState(!config.useMockData)
  const [bootError, setBootError] = useState('')
  const [expired, setExpired] = useState(false)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    if (config.useMockData) return
    let alive = true
    setLoading(true); setBootError('')
    const token = config.studentToken
    if (!token) { setLoading(false); return }
    const restore = token.startsWith('acct_') ? request<Account>('/api/auth/me') : request<Account>('/api/auth/participant', {
      method:'POST', body:JSON.stringify({studentId:config.defaultStudentId,token}),
    })
    restore.then((value) => {
      if (!alive) return
      sessionStorage.setItem('mathmind.participant.id',value.student.id)
      if(value.token) sessionStorage.setItem('mathmind.participant.token',value.token)
      setAccount(value)
    }).catch((error) => {
      if (!alive) return
      if (error.status===401 || error.status===403) { clearSession(); setExpired(true) }
      else setBootError('We could not check your session. Your saved work is safe. Check your connection and retry.')
    }).finally(() => { if (alive) setLoading(false) })
    return () => { alive=false }
  },[attempt])

  useEffect(() => {
    const onExpiry = () => { clearSession(); setAccount(null); setExpired(true) }
    window.addEventListener('mathmind-session-expired',onExpiry)
    return () => window.removeEventListener('mathmind-session-expired',onExpiry)
  },[])

  useEffect(() => {
    if (!account?.expiresAt) return
    const timer = window.setTimeout(() => window.dispatchEvent(new Event('mathmind-session-expired')), Math.max(0,account.expiresAt*1000-Date.now()))
    return () => window.clearTimeout(timer)
  },[account])

  async function signOut(all=false) {
    await request('/api/auth/' + (all ? 'logout-all' : 'logout'),{method:'POST'})
    clearSession(); setAccount(null); setExpired(false)
  }

  if (loading) return <div role="status" className="flex min-h-screen items-center justify-center p-6 text-sm">Checking your secure session…</div>
  if (bootError) return <main className="mx-auto max-w-md space-y-5 p-8"><h1 className="heading text-2xl">Reconnect to MathMind</h1><p role="alert">{bootError}</p><Button onClick={() => setAttempt(v=>v+1)}>Retry connection</Button></main>
  if (config.useMockData || account) return <Context.Provider value={{account,signOut}}><div key={account?.student.id ?? 'demo'}>{children}</div></Context.Provider>
  return <SignIn expired={expired} onSignedIn={(value,token) => {
    sessionStorage.setItem('mathmind.participant.token',token)
    sessionStorage.setItem('mathmind.participant.id',value.student.id)
    setExpired(false); setAccount(value)
  }} />
}

function SignIn({expired,onSignedIn}:{expired:boolean;onSignedIn:(account:Account,token:string)=>void}) {
  const [mode,setMode] = useState<'login'|'register'|'recover'|'participant'>('login')
  const [username,setUsername] = useState(''); const [password,setPassword] = useState('')
  const [name,setName] = useState(''); const [recovery,setRecovery] = useState('')
  const [participantId,setParticipantId] = useState(''); const [participantToken,setParticipantToken] = useState('')
  const [busy,setBusy] = useState(false); const [error,setError] = useState('')
  const [saved,setSaved] = useState(false)
  const [created,setCreated] = useState<(Account & {token:string;recoveryCode:string}) | null>(null)
  const [replacement,setReplacement] = useState('')
  function switchMode(next:typeof mode) { setMode(next); setError(''); setPassword(''); setRecovery(''); setReplacement(''); setSaved(false) }
  async function submit(event:FormEvent) {
    event.preventDefault(); setBusy(true); setError('')
    try {
      // Fail visibly instead of creating an account that cannot save its session.
      sessionStorage.setItem('mathmind.storage-check','1'); sessionStorage.removeItem('mathmind.storage-check')
      if(mode==='recover') {
        const result=await request<{recoveryCode:string}>('/api/auth/recover',{method:'POST',body:JSON.stringify({username,password,recoveryCode:recovery.trim()})})
        setReplacement(result.recoveryCode); setPassword(''); setRecovery(''); return
      }
      if(mode==='participant') {
        const value=await request<Account>('/api/auth/participant',{method:'POST',body:JSON.stringify({studentId:participantId.trim(),token:participantToken.trim()})})
        onSignedIn(value,value.token!); return
      }
      const value=await request<Account & {token:string;recoveryCode?:string}>(`/api/auth/${mode}`,{method:'POST',body:JSON.stringify({username,password,...(mode==='register'?{name}: {})})})
      setPassword('')
      if(value.recoveryCode) setCreated({...value,recoveryCode:value.recoveryCode})
      else onSignedIn(value,value.token)
    } catch(e) { setError((e as Error).message) } finally { setBusy(false) }
  }
  const recoveryCode=created?.recoveryCode || replacement
  return <main className="min-h-screen bg-[#fafafa] px-4 py-8 sm:py-14"><div className="mx-auto max-w-5xl"><a href="/" className="heading inline-flex items-center gap-3 text-lg font-semibold"><span className="flex h-9 w-9 items-center justify-center rounded-xl bg-accent-600 text-white">M</span>MathMind AI</a>
    <div className="mt-8 grid gap-8 lg:grid-cols-2 lg:gap-16"><section className="py-2 sm:py-8"><span className="text-xs font-semibold uppercase tracking-widest text-accent-600">Your SAT Math routine</span><h1 className="heading mt-4 text-3xl font-semibold leading-tight sm:text-4xl">A clear plan.<br/>Progress that belongs to you.</h1><p className="mt-5 max-w-md text-sm leading-7 text-charcoal-muted">Set your goal, build a weekly plan and practise the skills that need your attention. Your account keeps your answers, bookmarks and progress together across devices.</p><ul className="mt-7 space-y-4 text-sm"><li className="flex gap-3"><ShieldCheck className="h-5 w-5 shrink-0 text-accent-600"/>Individual learning records</li><li className="flex gap-3"><LockKeyhole className="h-5 w-5 shrink-0 text-accent-600"/>No email or real name required</li></ul></section>
    <section aria-label="Student account" className="rounded-2xl border border-line bg-white p-6 shadow-sm sm:p-8">
      {recoveryCode ? <div className="space-y-5"><h2 className="heading text-2xl font-semibold">Save your recovery code</h2><p className="text-sm leading-6 text-charcoal-muted">{replacement ? 'Your password has been reset and all previous sessions signed out. This replaces your previous recovery code.' : 'Your account is ready. Keep your username and this private code somewhere safe, such as a password manager.'} We show this code once. Use it to reset a forgotten password; anyone with it can recover your account.</p><p className="text-sm">Username: <strong>{username.toLowerCase()}</strong></p><code className="block select-all break-all rounded-xl bg-ink-50 p-4 text-sm">{recoveryCode}</code><label className="flex gap-3 text-sm"><input type="checkbox" className="h-5 w-5 shrink-0" checked={saved} onChange={e=>setSaved(e.target.checked)}/>I have saved my username and recovery code.</label><Button className="min-h-11 w-full" disabled={!saved} onClick={() => { if(created) onSignedIn(created,created.token); else switchMode('login') }}>{created ? 'Continue to my overview' : 'Sign in with new password'}<ArrowRight className="h-4 w-4"/></Button></div> : <>
      <h2 className="heading text-2xl font-semibold">{mode==='register' ? 'Create your account' : mode==='recover' ? 'Recover your account' : mode==='participant' ? 'Research participant sign-in' : 'Welcome back'}</h2>
      <p className="mt-2 text-sm leading-6 text-charcoal-muted">{mode==='register' ? 'Choose a username and a password of at least 15 characters. A nickname is fine.' : mode==='recover' ? 'Enter your username, saved recovery code and a new password. All existing sessions will be signed out.' : mode==='participant' ? 'Use the individual credentials issued by your study administrator.' : 'Sign in to continue your own study plan.'}</p>
      {expired && <p role="status" className="mt-4 rounded-lg bg-amber-50 p-3 text-sm">Your session ended. Sign in again to continue your saved work.</p>}
      <form onSubmit={submit} className="mt-6 space-y-4">
        {mode==='register' && <label className="test-label">Display name<input required maxLength={80} autoComplete="nickname" value={name} onChange={e=>setName(e.target.value)} /></label>}
        {mode==='participant' ? <><label className="test-label">Participant ID<input required maxLength={100} autoComplete="username" value={participantId} onChange={e=>setParticipantId(e.target.value)}/></label><label className="test-label">Participant token<input required type="password" maxLength={200} autoComplete="current-password" value={participantToken} onChange={e=>setParticipantToken(e.target.value)}/></label></> : <>
        <label className="test-label">Username<input required minLength={3} maxLength={32} pattern="[A-Za-z0-9_.\-]+" autoCapitalize="none" spellCheck={false} autoComplete="username" value={username} onChange={e=>setUsername(e.target.value)} aria-describedby="username-help"/><span id="username-help" className="text-xs font-normal text-charcoal-muted">3–32 letters, numbers, dots, underscores or hyphens.</span></label>
        {mode==='recover' && <label className="test-label">Recovery code<input required minLength={20} maxLength={128} autoComplete="off" value={recovery} onChange={e=>setRecovery(e.target.value)}/></label>}
        <label className="test-label">{mode==='recover' ? 'New password' : 'Password'}<input required type="password" minLength={15} maxLength={128} autoComplete={mode==='login'?'current-password':'new-password'} value={password} onChange={e=>setPassword(e.target.value)}/></label></>}
        {error && <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <Button type="submit" className="min-h-11 w-full" disabled={busy}>{busy ? 'Please wait…' : mode==='register' ? 'Create account' : mode==='recover' ? 'Reset password' : 'Sign in'}<ArrowRight className="h-4 w-4"/></Button>
      </form><div className="mt-5 flex flex-wrap gap-x-5 gap-y-3 text-sm"><button className="min-h-10 text-accent-700 underline underline-offset-4" onClick={()=>switchMode(mode==='register'?'login':'register')}>{mode==='register'?'Already have an account? Sign in':'Create an account'}</button>{mode==='login' ? <button className="min-h-10 text-charcoal-muted underline underline-offset-4" onClick={()=>switchMode('recover')}>Forgot password?</button> : mode!=='register' && <button className="min-h-10 text-accent-700 underline underline-offset-4" onClick={()=>switchMode('login')}>Back to sign in</button>}</div>
      {mode!=='participant' && <button onClick={()=>switchMode('participant')} className="mt-6 min-h-10 text-xs text-charcoal-muted underline underline-offset-4">I have research participant credentials</button>}
      <p className="mt-4 text-xs leading-5 text-charcoal-muted">Your account uses an eight-hour session in this browser tab. Sign out when using a shared device. Existing demo records remain separate from new accounts.</p></>}
    </section></div></div></main>
}
