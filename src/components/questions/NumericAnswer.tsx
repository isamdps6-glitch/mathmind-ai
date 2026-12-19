import { validNumeric } from '@/lib/numeric'

export function NumericAnswer({ value, onChange, disabled, correct }: { value: string; onChange: (v: string) => void; disabled?: boolean; correct?: string }) {
  const invalid = value.trim() !== '' && !validNumeric(value)
  return <div className="mt-5 space-y-2"><label className="test-label">Your answer<input type="text" inputMode="text" maxLength={20} value={value} onChange={(e) => onChange(e.target.value)} disabled={disabled} aria-invalid={invalid} className="max-w-xs text-lg tnum" autoComplete="off" /></label>
    <p className={invalid ? 'text-xs text-red-700' : 'text-xs text-charcoal-muted'}>{invalid ? 'Enter a valid number or fraction, such as 12, −3.5 or 2/3.' : 'Enter an integer, decimal or fraction. Use a fraction for a repeating decimal; omit units.'}</p>
    {correct !== undefined && <p className="mt-3 rounded-lg bg-green-50 p-3 text-sm text-green-800">Correct answer: <strong>{correct}</strong></p>}</div>
}
