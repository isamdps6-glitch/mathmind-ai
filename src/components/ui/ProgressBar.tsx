import { cx } from '@/lib/format'

interface ProgressBarProps {
  /** Fraction in [0, 1]. */
  value: number
  color?: string
  className?: string
  trackClassName?: string
  height?: number
}

export function ProgressBar({
  value,
  color = '#7c3aed',
  className,
  trackClassName,
  height = 8,
}: ProgressBarProps) {
  const clamped = Math.max(0, Math.min(1, value))
  return (
    <div
      className={cx('w-full overflow-hidden rounded-full bg-gray-100', trackClassName, className)}
      style={{ height }}
      role="progressbar"
      aria-valuenow={Math.round(clamped * 100)}
      aria-valuemin={0}
      aria-valuemax={100}
    >
      <div
        className="h-full rounded-full transition-all duration-500"
        style={{ width: `${clamped * 100}%`, backgroundColor: color }}
      />
    </div>
  )
}
