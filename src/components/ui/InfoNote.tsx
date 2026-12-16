import type { ReactNode } from 'react'
import { cx } from '@/lib/format'

type Tone = 'neutral' | 'accent'

/**
 * A quiet contextual callout used for methodology / integration notes, so the
 * "where the real models plug in" explanations read consistently everywhere.
 */
export function InfoNote({
  icon,
  title,
  children,
  tone = 'neutral',
  action,
}: {
  icon: ReactNode
  title: string
  children: ReactNode
  tone?: Tone
  action?: ReactNode
}) {
  return (
    <div
      className={cx(
        'flex items-start gap-3 rounded-xl border p-4',
        tone === 'accent'
          ? 'border-accent-100 bg-accent-50/50'
          : 'border-line bg-white',
      )}
    >
      <span
        className={cx(
          'mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg',
          tone === 'accent' ? 'bg-accent-100 text-accent-600' : 'bg-ink-50 text-charcoal-muted',
        )}
      >
        {icon}
      </span>
      <div className="min-w-0 text-sm">
        <p
          className={cx(
            'font-medium',
            tone === 'accent' ? 'text-accent-900' : 'text-charcoal',
          )}
        >
          {title}
        </p>
        <p
          className={cx(
            'mt-0.5 leading-relaxed',
            tone === 'accent' ? 'text-accent-800/80' : 'text-charcoal-muted',
          )}
        >
          {children}
        </p>
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  )
}
