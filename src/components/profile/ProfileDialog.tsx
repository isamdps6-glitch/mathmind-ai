import { useEffect, useState } from 'react'
import { RotateCcw, X } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { cx } from '@/lib/format'
import { initialsFrom, useStudent, type EditableProfile } from '@/context/StudentContext'
import { TOPICS } from '@/config/topics'
import { isMockMode } from '@/services/api'
import { useAccount } from '@/context/AccountContext'

interface ProfileDialogProps {
  open: boolean
  onClose: () => void
}

const GRADE_OPTIONS = ['Grade 9', 'Grade 10', 'Grade 11', 'Grade 12', 'First year']

export function ProfileDialog({ open, onClose }: ProfileDialogProps) {
  const { student, updateStudent, resetStudent } = useStudent()
  const {account} = useAccount()
  const [error,setError] = useState('')
  const [saving,setSaving] = useState(false)
  const [form, setForm] = useState<EditableProfile>({
    name: student.name,
    email: student.email,
    gradeLevel: student.gradeLevel,
    cohort: student.cohort,
  })

  // Re-sync the form whenever the dialog is (re)opened.
  useEffect(() => {
    if (open) {
      setForm({
        name: student.name,
        email: student.email,
        gradeLevel: student.gradeLevel,
        cohort: student.cohort,
      })
    }
  }, [open, student])

  if (!open) return null

  async function save() {
    setSaving(true); setError('')
    try { await updateStudent({
      name: form.name.trim() || student.name,
      email: form.email.trim(),
      gradeLevel: form.gradeLevel,
      cohort: form.cohort,
    }); onClose() } catch(e) { setError((e as Error).message) } finally { setSaving(false) }
  }

  const previewInitials = initialsFrom(form.name || student.name)

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-charcoal/25 backdrop-blur-sm" onClick={onClose} />

      <div className="relative w-full max-w-md overflow-hidden rounded-2xl bg-white shadow-pop">
        <div className="flex items-center justify-between border-b border-line px-5 py-4">
          <div>
            <h2 className="heading text-base font-semibold">Student profile</h2>
            <p className="mt-0.5 text-xs text-charcoal-muted">
              Personalise your learning experience.
            </p>
          </div>
          <button
            onClick={onClose}
            className="rounded-md p-1 text-charcoal-muted hover:bg-ink-50"
            aria-label="Close"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-4 px-5 py-5">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-accent-600 text-sm font-semibold text-white">
              {previewInitials}
            </div>
            <p className="text-xs text-charcoal-muted">
              Your initials update automatically from your name.
            </p>
          </div>

          <Field label="Full name">
            <input
              value={form.name}
              onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
              className={inputCls}
              placeholder="e.g. Jordan Lee"
            />
          </Field>

          {isMockMode && <Field label="Email">
            <input
              value={form.email}
              type="email"
              onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
              className={inputCls}
              placeholder="you@example.com"
            />
          </Field>}

          <div className="grid grid-cols-2 gap-3">
            <Field label="Grade level">
              <select
                value={form.gradeLevel}
                onChange={(e) => setForm((f) => ({ ...f, gradeLevel: e.target.value }))}
                className={inputCls}
              >
                {!GRADE_OPTIONS.includes(form.gradeLevel) && (
                  <option value={form.gradeLevel}>{form.gradeLevel}</option>
                )}
                {GRADE_OPTIONS.map((g) => (
                  <option key={g} value={g}>
                    {g}
                  </option>
                ))}
              </select>
            </Field>

            {isMockMode && <Field label="Study cohort">
              <select
                value={form.cohort}
                onChange={(e) =>
                  setForm((f) => ({ ...f, cohort: e.target.value as EditableProfile['cohort'] }))
                }
                className={inputCls}
              >
                <option value="adaptive">Adaptive</option>
                <option value="conventional">Conventional</option>
              </select>
            </Field>}
          </div>

          {isMockMode && <p className="text-[11px] leading-relaxed text-charcoal-faint">
            The study cohort is used by the research dashboard to compare adaptive and
            conventional practice. There are {TOPICS.length} assessed topics in total.
          </p>}
          {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
          {account?.participant && <p className="text-xs text-charcoal-muted">Your study administrator manages this participant profile.</p>}
        </div>

        <div className="flex items-center justify-between border-t border-line px-5 py-4">
          {isMockMode && <button
            onClick={resetStudent}
            className="inline-flex items-center gap-1.5 text-xs font-medium text-charcoal-muted hover:text-charcoal"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset to default
          </button>}
          <div className="flex gap-2">
            <Button variant="secondary" size="sm" onClick={onClose}>
              Cancel
            </Button>
            <Button size="sm" disabled={saving || !!account?.participant} onClick={save}>
              {saving ? 'Saving…' : 'Save changes'}
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}

const inputCls = cx(
  'w-full rounded-lg border border-line bg-white px-3 py-2 text-sm text-charcoal',
  'placeholder:text-charcoal-faint focus:border-accent-400 focus:outline-none',
  'focus:ring-2 focus:ring-accent-100',
)

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-medium text-charcoal-light">{label}</span>
      {children}
    </label>
  )
}
