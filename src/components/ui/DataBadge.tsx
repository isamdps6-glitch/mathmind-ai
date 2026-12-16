import type { ReactNode } from 'react'
import { CircleDot, FlaskConical } from 'lucide-react'
import { cx } from '@/lib/format'

/**
 * Marks the provenance of what's on screen so demonstration content is never
 * confused with a student's real work.
 *
 *  - `demo` — synthetic, pre-seeded data illustrating the interface.
 *  - `live` — results computed from the student's own answers this session.
 */
type Variant = 'demo' | 'live'

const styles: Record<Variant, { cls: string; icon: ReactNode; label: string; title: string }> = {
  demo: {
    cls: 'bg-amber-50 text-amber-700 ring-1 ring-inset ring-amber-200/70',
    icon: <FlaskConical className="h-3 w-3" />,
    label: 'Demonstration data',
    title: 'Synthetic demonstration data — not real student data or research results.',
  },
  live: {
    cls: 'bg-emerald-50 text-emerald-700 ring-1 ring-inset ring-emerald-200/70',
    icon: <CircleDot className="h-3 w-3" />,
    label: 'Your results',
    title: 'Computed from your answers in this session.',
  },
}

export function DataBadge({
  variant,
  children,
  className,
}: {
  variant: Variant
  children?: ReactNode
  className?: string
}) {
  const s = styles[variant]
  return (
    <span
      className={cx(
        'inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-medium',
        s.cls,
        className,
      )}
      title={s.title}
    >
      {s.icon}
      {children ?? s.label}
    </span>
  )
}
