import type { Difficulty, ErrorCategory, Topic, TopicId } from '@/types'

/** Canonical list of assessed topics, with display metadata. */
export const TOPICS: Topic[] = [
  {
    id: 'algebra',
    name: 'Algebra',
    description: 'Linear equations, systems, functions and expressions.',
  },
  {
    id: 'advanced-math',
    name: 'Advanced Mathematics',
    description: 'Quadratics, polynomials, exponentials and nonlinear models.',
  },
  {
    id: 'data-analysis',
    name: 'Data Analysis',
    description: 'Ratios, statistics, probability and quantitative reasoning.',
  },
  {
    id: 'geometry-trig',
    name: 'Geometry & Trigonometry',
    description: 'Shapes, angles, coordinate geometry and trigonometry.',
  },
]

export const TOPIC_MAP: Record<TopicId, Topic> = TOPICS.reduce(
  (acc, t) => {
    acc[t.id] = t
    return acc
  },
  {} as Record<TopicId, Topic>,
)

export function topicName(id: TopicId): string {
  return TOPIC_MAP[id]?.name ?? id
}

/** Stable colour per topic, used across charts and badges. */
export const TOPIC_COLORS: Record<TopicId, string> = {
  algebra: '#7c3aed',
  'advanced-math': '#2563eb',
  'data-analysis': '#0d9488',
  'geometry-trig': '#d97706',
}

export const DIFFICULTY_LABELS: Record<Difficulty, string> = {
  easy: 'Easy',
  medium: 'Medium',
  hard: 'Hard',
}

export const DIFFICULTY_COLORS: Record<Difficulty, string> = {
  easy: '#0d9488',
  medium: '#d97706',
  hard: '#dc2626',
}

export const ERROR_CATEGORY_COLORS: Record<ErrorCategory, string> = {
  conceptual: '#7c3aed',
  calculation: '#2563eb',
  misinterpretation: '#d97706',
  'time-pressure': '#dc2626',
}
