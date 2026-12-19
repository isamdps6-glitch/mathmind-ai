import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import type { Student } from '@/types'
import { MOCK_STUDENT } from '@/services/mockData'
import { config } from '@/config/env'

const STORAGE_KEY = `mathmind.student.profile.${config.defaultStudentId}`
const BASE_STUDENT: Student = { ...MOCK_STUDENT, id: config.defaultStudentId, ...(config.useMockData ? {} : { name: 'MathMind Student', email: '', avatarInitials: 'MS' }) }

/** Derive up-to-two-letter initials from a display name. */
export function initialsFrom(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean)
  if (parts.length === 0) return '—'
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
}

/** Fields a student may edit. The id stays fixed so API calls remain stable. */
export type EditableProfile = Pick<Student, 'name' | 'email' | 'gradeLevel' | 'cohort'>

interface StudentContextValue {
  student: Student
  /** Merge-update the editable profile fields; initials are kept in sync. */
  updateStudent: (patch: Partial<EditableProfile>) => void
  /** Restore the default demonstration profile. */
  resetStudent: () => void
}

const StudentContext = createContext<StudentContextValue | null>(null)

function loadInitial(): Student {
  try {
    const legacy = !sessionStorage.getItem('mathmind.participant.id') ? localStorage.getItem('mathmind.student.profile') : null
    const raw = localStorage.getItem(STORAGE_KEY) || legacy
    if (raw) {
      const parsed = JSON.parse(raw) as Partial<Student>
      return { ...BASE_STUDENT, ...parsed, id: config.defaultStudentId }
    }
  } catch {
    /* ignore malformed storage and fall back to the default */
  }
  return BASE_STUDENT
}

export function StudentProvider({ children }: { children: ReactNode }) {
  const [student, setStudent] = useState<Student>(loadInitial)

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(student))
    } catch {
      /* storage may be unavailable (private mode) — not fatal */
    }
  }, [student])

  const updateStudent = useCallback((patch: Partial<EditableProfile>) => {
    setStudent((prev) => {
      const next = { ...prev, ...patch }
      if (patch.name) next.avatarInitials = initialsFrom(patch.name)
      return next
    })
  }, [])

  const resetStudent = useCallback(() => setStudent(BASE_STUDENT), [])

  const value = useMemo(
    () => ({ student, updateStudent, resetStudent }),
    [student, updateStudent, resetStudent],
  )

  return <StudentContext.Provider value={value}>{children}</StudentContext.Provider>
}

export function useStudent(): StudentContextValue {
  const ctx = useContext(StudentContext)
  if (!ctx) throw new Error('useStudent must be used within a StudentProvider')
  return ctx
}
