import type { ReactNode } from 'react'
import { cx } from '@/lib/format'

interface CardProps {
  children: ReactNode
  className?: string
  /** Remove default padding (for tables / custom layouts). */
  flush?: boolean
}

export function Card({ children, className, flush }: CardProps) {
  return <div className={cx('card', !flush && 'p-5', className)}>{children}</div>
}

interface CardHeaderProps {
  title: string
  subtitle?: string
  /** Small uppercase label shown above the title. */
  eyebrow?: string
  /** Rendered muted and inline beside the title — not a coloured chip. */
  icon?: ReactNode
  action?: ReactNode
  className?: string
}

export function CardHeader({
  title,
  subtitle,
  eyebrow,
  icon,
  action,
  className,
}: CardHeaderProps) {
  return (
    <div className={cx('mb-4 flex items-start justify-between gap-3', className)}>
      <div className="min-w-0">
        {eyebrow && <p className="eyebrow mb-1">{eyebrow}</p>}
        <h3 className="flex items-center gap-2 text-[15px] font-semibold tracking-tight text-charcoal">
          {icon && <span className="text-charcoal-faint">{icon}</span>}
          {title}
        </h3>
        {subtitle && <p className="mt-1 text-xs text-charcoal-muted">{subtitle}</p>}
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  )
}
