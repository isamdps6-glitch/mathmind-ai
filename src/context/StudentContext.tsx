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
import { useAccount } from './AccountContext'
import { request } from '@/services/api'

const STORAGE_KEY = 'mathmind.student.profile.local_demo'
const BASE_STUDENT: Student = { ...MOCK_STUDENT, id: 'local_demo' }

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
  updateStudent: (patch: Partial<EditableProfile>) => Promise<void>
  /** Restore the default demonstration profile. */
  resetStudent: () => void
}

const StudentContext = createContext<StudentContextValue | null>(null)

function loadInitial(): Student {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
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
  const { account } = useAccount()
  const [student, setStudent] = useState<Student>(() => account ? { ...account.student, avatarInitials: initialsFrom(account.student.name) } : loadInitial())

  useEffect(() => {
    if (!config.useMockData) return
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(student))
    } catch {
      /* storage may be unavailable (private mode) — not fatal */
    }
  }, [student])

  const updateStudent = useCallback(async (patch: Partial<EditableProfile>) => {
    if (!config.useMockData) {
      const value = await request<{student:Student}>('/api/auth/profile',{method:'PUT',body:JSON.stringify({name:patch.name ?? student.name,gradeLevel:patch.gradeLevel ?? student.gradeLevel})})
      setStudent({...value.student,avatarInitials:initialsFrom(value.student.name)})
    } else setStudent(prev => ({...prev,...patch,avatarInitials:initialsFrom(patch.name ?? prev.name)}))
  }, [student])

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
