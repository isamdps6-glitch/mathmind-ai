import { useEffect, useState } from 'react'
import { Card } from './ui/Card'
import { Button } from './ui/Button'
import { config } from '@/config/env'
import { request, isMockMode } from '@/services/api'

export function ParticipantConnection() {
  const [id, setId] = useState(config.defaultStudentId); const [token, setToken] = useState(''); const [auth, setAuth] = useState('')
  useEffect(() => { if (!isMockMode) request<{ studentAuth: string }>('/api/health').then((r) => setAuth(r.studentAuth)).catch(() => undefined) }, [])
  function connect() {
    sessionStorage.setItem('mathmind.participant.id',id.trim()); sessionStorage.setItem('mathmind.participant.token',token.trim()); window.location.reload()
  }
  function reset() { sessionStorage.removeItem('mathmind.participant.id'); sessionStorage.removeItem('mathmind.participant.token'); window.location.reload() }
  return <Card><details><summary className="cursor-pointer text-sm font-semibold">Participant connection</summary><div className="mt-4 space-y-4"><p className="text-xs leading-relaxed text-charcoal-muted">Use the participant ID and individual token issued by your study administrator. This browser tab stores the token for the current browser session. Changing participant reloads the app and selects that participant’s saved tests and plan.</p>
    {auth && <p className="rounded-lg bg-ink-50 p-3 text-xs">{auth === 'enforced' ? 'The server enforces individual student tokens.' : 'Public demonstration mode: individual tokens are not enforced by the current server configuration. Real participant collection requires the existing server authentication gate to be enabled.'}</p>}
    <div className="grid gap-3 sm:grid-cols-2"><label className="test-label">Participant ID<input value={id} onChange={(e) => setId(e.target.value)} maxLength={100} autoComplete="off" /></label><label className="test-label">Student token<input type="password" value={token} onChange={(e) => setToken(e.target.value)} autoComplete="off" /></label></div><div className="flex flex-wrap gap-3"><Button disabled={!id.trim() || !token.trim() || isMockMode} onClick={connect}>Connect participant</Button><Button variant="secondary" onClick={reset}>Use deployment default</Button></div></div></details></Card>
}
