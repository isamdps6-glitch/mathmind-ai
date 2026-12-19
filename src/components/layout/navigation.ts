import type { LucideIcon } from 'lucide-react'
import {
  BarChart3,
  Brain,
  ClipboardCheck,
  LayoutDashboard,
  Lightbulb,
  Microscope,
} from 'lucide-react'

export interface NavItem {
  to: string
  label: string
  icon: LucideIcon
  description: string
}

export const NAV_ITEMS: NavItem[] = [
  { to: '/study', label: 'My study plan', icon: ClipboardCheck, description: 'Daily work, goals and availability' },
  { to: '/review', label: 'Mistakes & bookmarks', icon: Brain, description: 'Spaced retries and saved questions' },
  { to: '/lessons', label: 'Skill lessons', icon: Lightbulb, description: 'Concepts, examples and calculator strategies' },
  { to: '/question-bank', label: 'Question bank & sources', icon: Microscope, description: 'Coverage and official framework alignment' },
  { to: '/tests', label: 'Tests & SAT simulations', icon: ClipboardCheck, description: 'Varied tests, adaptive modules and answer review' },
  {
    to: '/',
    label: 'Overview',
    icon: LayoutDashboard,
    description: 'Your learning at a glance',
  },
  {
    to: '/diagnostic',
    label: 'Diagnostic Assessment',
    icon: ClipboardCheck,
    description: 'Identify strengths and weaknesses',
  },
  {
    to: '/practice',
    label: 'Practice',
    icon: Brain,
    description: 'Adaptive question practice',
  },
  {
    to: '/progress',
    label: 'My Progress',
    icon: BarChart3,
    description: 'Track improvement over time',
  },
  {
    to: '/insights',
    label: 'Learning Insights',
    icon: Lightbulb,
    description: 'Understand your error patterns',
  },
  {
    to: '/research',
    label: 'Research',
    icon: Microscope,
    description: 'Study design and outcomes',
  },
]

/** Resolve the page title for a given pathname. */
export function titleForPath(pathname: string): string {
  const exact = NAV_ITEMS.find((item) => item.to === pathname)
  if (exact) return exact.label
  const prefix = NAV_ITEMS.filter((item) => item.to !== '/').find((item) =>
    pathname.startsWith(item.to),
  )
  return prefix?.label ?? 'Overview'
}
