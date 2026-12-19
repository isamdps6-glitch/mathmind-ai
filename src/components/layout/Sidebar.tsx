import { NavLink } from 'react-router-dom'
import { X } from 'lucide-react'
import { cx } from '@/lib/format'
import { isMockMode } from '@/services/api'
import { NAV_ITEMS } from './navigation'

interface SidebarProps {
  open: boolean
  onClose: () => void
}

export function Sidebar({ open, onClose }: SidebarProps) {
  return (
    <>
      {/* Mobile backdrop */}
      {open && (
        <div
          className="fixed inset-0 z-30 bg-charcoal/20 backdrop-blur-sm lg:hidden"
          onClick={onClose}
          aria-hidden
        />
      )}

      <aside
        className={cx(
          'fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-line bg-white',
          'transition-transform duration-200 lg:translate-x-0',
          open ? 'visible translate-x-0' : 'invisible -translate-x-full lg:visible',
        )}
      >
        <div className="flex h-16 items-center justify-between px-5">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent-600 font-display text-base font-semibold text-white">
              M
            </div>
            <div className="leading-tight">
              <div className="heading text-[15px] font-semibold">MathMind AI</div>
              <div className="text-[11px] text-charcoal-muted">Adaptive learning</div>
            </div>
          </div>
          <button
            className="rounded-md p-1 text-charcoal-muted hover:bg-ink-50 lg:hidden"
            onClick={onClose}
            aria-label="Close navigation"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="min-h-0 flex-1 space-y-0.5 overflow-y-auto px-3 py-2" aria-label="Main navigation">
          {NAV_ITEMS.filter(item=>!['/research','/question-bank','/insights','/diagnostic'].includes(item.to)).sort((a,b)=>['/','/study','/practice','/tests','/review','/lessons','/progress'].indexOf(a.to)-['/','/study','/practice','/tests','/review','/lessons','/progress'].indexOf(b.to)).map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              onClick={onClose}
              className={({ isActive }) =>
                cx('nav-link', isActive && 'nav-link-active')
              }
            >
              <item.icon className="h-[18px] w-[18px]" strokeWidth={1.9} />
              <span>{item.label}</span>
            </NavLink>
          ))}
          <details className="pt-4"><summary className="cursor-pointer px-3 py-3 text-xs font-semibold text-charcoal-muted">Resources & research</summary>{NAV_ITEMS.filter(item=>['/research','/question-bank','/insights','/diagnostic'].includes(item.to)).map(item=><NavLink key={item.to} to={item.to} onClick={onClose} className={({isActive})=>cx('nav-link',isActive && 'nav-link-active')}><item.icon className="h-[18px] w-[18px]" /><span>{item.label}</span></NavLink>)}</details>
        </nav>

        <div className="p-3">
          <div className="rounded-lg border border-line bg-ink-50/60 p-3">
            <p className="flex items-center gap-1.5 text-[11px] font-semibold text-charcoal">
              <span className={cx('h-1.5 w-1.5 rounded-full', isMockMode ? 'bg-amber-500' : 'bg-emerald-500')} />
              SAT Math practice
            </p>
            <p className="mt-1.5 text-[11px] leading-relaxed text-charcoal-muted">
              {isMockMode
                ? 'No backend is connected, so the interface runs on labelled demonstration data.'
                : 'Learn a skill, practise it, then revisit earlier mistakes. Your progress grows from your recorded answers.'}
            </p>
          </div>
        </div>
      </aside>
    </>
  )
}
