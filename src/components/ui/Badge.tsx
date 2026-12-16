import type { ReactNode } from 'react'
import { cx } from '@/lib/format'
import type { Difficulty, TopicId } from '@/types'
import { DIFFICULTY_COLORS, DIFFICULTY_LABELS, TOPIC_COLORS, topicName } from '@/config/topics'

type Tone = 'neutral' | 'accent' | 'green' | 'amber' | 'red'

const toneClasses: Record<Tone, string> = {
  neutral: 'bg-gray-100 text-charcoal-light',
  accent: 'bg-accent-50 text-accent-700',
  green: 'bg-emerald-50 text-emerald-700',
  amber: 'bg-amber-50 text-amber-700',
  red: 'bg-red-50 text-red-700',
}

export function Badge({
  children,
  tone = 'neutral',
  className,
}: {
  children: ReactNode
  tone?: Tone
  className?: string
}) {
  return (
    <span
      className={cx(
        'inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium',
        toneClasses[tone],
        className,
      )}
    >
      {children}
    </span>
  )
}

/** Coloured dot + label badge for a topic. */
export function TopicBadge({ topic }: { topic: TopicId }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-md bg-gray-100 px-2 py-0.5 text-xs font-medium text-charcoal-light">
      <span
        className="h-2 w-2 rounded-full"
        style={{ backgroundColor: TOPIC_COLORS[topic] }}
      />
      {topicName(topic)}
    </span>
  )
}

export function DifficultyBadge({ difficulty }: { difficulty: Difficulty }) {
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-md px-2 py-0.5 text-xs font-medium"
      style={{
        backgroundColor: `${DIFFICULTY_COLORS[difficulty]}14`,
        color: DIFFICULTY_COLORS[difficulty],
      }}
    >
      {DIFFICULTY_LABELS[difficulty]}
    </span>
  )
}
