import type { ReactNode } from 'react'
import { cx } from '@/lib/format'

interface StatCardProps {
  label: string
  value: string
  icon: ReactNode
  /** Optional trend text, e.g. "+6 pts this week". */
  trend?: string
  trendTone?: 'up' | 'down' | 'neutral'
  iconColor?: string
}

export function StatCard({
  label,
  value,
  icon,
  trend,
  trendTone = 'neutral',
  iconColor = '#7c3aed',
}: StatCardProps) {
  return (
    <div className="card px-4 py-3.5">
      <div className="flex items-center gap-2">
        <span
          className="flex h-6 w-6 items-center justify-center rounded-md"
          style={{ backgroundColor: `${iconColor}14`, color: iconColor }}
        >
          {icon}
        </span>
        <span className="text-xs font-medium text-charcoal-muted">{label}</span>
      </div>
      <div className="mt-2.5 text-[26px] font-semibold leading-none tracking-tight text-charcoal tnum">
        {value}
      </div>
      {trend && (
        <div
          className={cx(
            'mt-2 text-[11px] font-medium',
            trendTone === 'up' && 'text-emerald-600',
            trendTone === 'down' && 'text-red-500',
            trendTone === 'neutral' && 'text-charcoal-faint',
          )}
        >
          {trend}
        </div>
      )}
    </div>
  )
}
