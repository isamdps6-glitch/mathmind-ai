import { useState } from 'react'
import { Bell, Check, ChevronDown, Menu, Settings, UserRound } from 'lucide-react'
import { useLocation } from 'react-router-dom'
import { isMockMode } from '@/services/api'
import { useStudent } from '@/context/StudentContext'
import { ProfileDialog } from '@/components/profile/ProfileDialog'
import { titleForPath } from './navigation'
import { useAccount } from '@/context/AccountContext'

export function Topbar({ onOpenSidebar }: { onOpenSidebar: () => void }) {
  const { pathname } = useLocation()
  const { student } = useStudent()
  const { account, signOut } = useAccount()
  const [logoutError, setLogoutError] = useState('')
  const [signingOut, setSigningOut] = useState(false)
  async function logout(all=false) {
    setSigningOut(true); setLogoutError('')
    try { await signOut(all) } catch { setLogoutError('Could not sign out on the server. Check your connection and retry.') }
    finally { setSigningOut(false) }
  }
  const [notifOpen, setNotifOpen] = useState(false)
  const [profileOpen, setProfileOpen] = useState(false)
  const [editOpen, setEditOpen] = useState(false)

  const firstName = student.name.split(' ')[0]

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-line bg-canvas/85 px-4 backdrop-blur lg:px-8">
      <div className="flex items-center gap-3">
        <button
          className="rounded-md p-1.5 text-charcoal-muted hover:bg-ink-50 lg:hidden"
          onClick={onOpenSidebar}
          aria-label="Open navigation"
        >
          <Menu className="h-5 w-5" />
        </button>
        <div>
          <h1 className="heading text-[17px] font-semibold leading-tight">
            {titleForPath(pathname)}
          </h1>
          <p className="hidden text-xs text-charcoal-muted sm:block">
            {student.name === 'MathMind Student' ? 'Make time for your next step' : `Welcome back, ${firstName}`}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2 sm:gap-3">
        {isMockMode && (
          <span className="hidden items-center gap-1.5 rounded-full border border-amber-200/70 bg-amber-50 px-2.5 py-1 text-[11px] font-medium text-amber-700 sm:inline-flex">
            <span className="h-1.5 w-1.5 rounded-full bg-amber-500" />
            Demo mode
          </span>
        )}

        {/* Notifications */}
        {isMockMode && <div className="relative">
          <button
            className="relative rounded-lg p-2 text-charcoal-muted hover:bg-ink-50"
            onClick={() => {
              setNotifOpen((v) => !v)
              setProfileOpen(false)
            }}
            aria-label="Notifications"
          >
            <Bell className="h-[18px] w-[18px]" />
          </button>

          {notifOpen && (
            <>
              <div className="fixed inset-0 z-10" onClick={() => setNotifOpen(false)} />
              <div className="absolute right-0 z-20 mt-2 w-80 overflow-hidden rounded-xl border border-line bg-white shadow-pop">
                <div className="flex items-center justify-between border-b border-line px-4 py-3">
                  <span className="text-sm font-semibold text-charcoal">Notifications</span>
                </div>
                <div className="flex flex-col items-center gap-2 px-4 py-8 text-center">
                  <span className="flex h-9 w-9 items-center justify-center rounded-full bg-ink-50 text-charcoal-muted">
                    <Check className="h-4 w-4" />
                  </span>
                  <p className="text-xs text-charcoal-muted">
                    You're all caught up — no new notifications.
                  </p>
                </div>
              </div>
            </>
          )}
        </div>}

        {/* Profile menu */}
        <div className="relative">
          <button
            onClick={() => {
              setProfileOpen((v) => !v)
              setNotifOpen(false)
            }}
            className="flex items-center gap-2.5 rounded-lg py-1 pl-1 pr-1.5 hover:bg-ink-50 sm:pr-2"
          >
            <span className="flex h-8 w-8 items-center justify-center rounded-full bg-accent-600 text-xs font-semibold text-white">
              {student.avatarInitials}
            </span>
            <span className="hidden leading-tight sm:block">
              <span className="block text-xs font-semibold text-charcoal">{student.name}</span>
              <span className="block text-[11px] text-charcoal-muted">{student.gradeLevel}</span>
            </span>
            <ChevronDown className="hidden h-3.5 w-3.5 text-charcoal-faint sm:block" />
          </button>

          {profileOpen && (
            <>
              <div className="fixed inset-0 z-10" onClick={() => setProfileOpen(false)} />
              <div className="absolute right-0 z-20 mt-2 w-64 overflow-hidden rounded-xl border border-line bg-white shadow-pop">
                <div className="flex items-center gap-3 border-b border-line px-4 py-3">
                  <span className="flex h-10 w-10 items-center justify-center rounded-full bg-accent-600 text-sm font-semibold text-white">
                    {student.avatarInitials}
                  </span>
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-charcoal">{student.name}</p>
                    <p className="truncate text-[11px] text-charcoal-muted">{student.email}</p>
                  </div>
                </div>
                <div className="px-4 py-2.5 text-[11px] text-charcoal-muted">
                  <div className="flex items-center justify-between py-1">
                    <span>Grade level</span>
                    <span className="font-medium text-charcoal-light">{student.gradeLevel}</span>
                  </div>
                  <div className="flex items-center justify-between py-1">
                    <span>Study cohort</span>
                    <span className="font-medium capitalize text-charcoal-light">
                      {student.cohort}
                    </span>
                  </div>
                </div>
                <div className="border-t border-line p-1.5">
                  <button
                    onClick={() => {
                      setProfileOpen(false)
                      setEditOpen(true)
                    }}
                    className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-charcoal hover:bg-ink-50"
                  >
                    <Settings className="h-4 w-4 text-charcoal-muted" />
                    {account?.participant ? 'Participant profile' : 'Edit profile'}
                  </button>
                  <div className="flex items-center gap-2 px-3 py-1.5 text-[11px] text-charcoal-faint">
                    <UserRound className="h-3 w-3" />
                    {isMockMode ? 'Saved to this browser' : account?.participant ? 'Research participant' : 'Saved to your account'}
                  </div>
                  {!isMockMode && <><button disabled={signingOut} onClick={() => logout()} className="min-h-11 w-full rounded-lg px-3 py-2 text-left text-sm hover:bg-ink-50">{signingOut ? 'Signing out…' : 'Sign out'}</button>{!account?.participant && <button disabled={signingOut} onClick={() => logout(true)} className="min-h-11 w-full rounded-lg px-3 py-2 text-left text-xs hover:bg-ink-50">Sign out all sessions</button>}{logoutError && <p role="alert" className="p-3 text-xs text-red-700">{logoutError}</p>}</>}
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      <ProfileDialog open={editOpen} onClose={() => setEditOpen(false)} />
    </header>
  )
}
