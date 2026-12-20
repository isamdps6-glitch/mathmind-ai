import { useState } from 'react'
import { BarChart, Bar, CartesianGrid, LineChart, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { FlaskConical, ShieldCheck } from 'lucide-react'
import { Card, CardHeader } from './ui/Card'
import { ErrorState, LoadingState } from './ui/States'
import { useAsync } from '@/hooks/useAsync'
import { request } from '@/services/api'
import { axisProps, gridProps, tooltipContentStyle } from './charts/chart'

type Metric = 'accuracy' | 'roc_auc' | 'log_loss' | 'brier'
type Scores = Record<Metric, number>
interface Model {
  model: string; test: Scores; ci95: Record<Metric, [number, number]>; ece: number
  calibration: { predicted: number; observed: number; count: number }[]
  roc: { fpr: number; tpr: number }[]; predict_seconds: number; train_seconds: number
}
interface Payload {
  schemaVersion: number; generatedFrom: string
  empirical: { dataset: string; models: Model[]; transfer_decision: string; limitations: string[]
    preprocessing: { source: string; license: string; attribution: string; transformations: string; outcome: string
      audit: Record<string, number>; splits: Record<string, { students: number; interactions: number; positive_rate: number }> }
    bootstrap: { replicates: number; unit: string; interval: string }
  }
  synthetic: { replicates: number; learners_per_replicate: number; limitations: string[]
    results: { tracer: number; condition: string; rmse: number; bonus: number; post_score: number
      post_score_paired_delta: { mean: number; ci95: [number, number] } }[] }
  currentModel: { version: string; parameters: Record<string, number>; status: string; recordPolicy: string }
  accessStatus: { dataset: string; status: string }[]
}
const names: Record<string, string> = { global_accuracy: 'Global accuracy', skill_accuracy: 'Skill accuracy', student_history: 'Student history', student_skill_history: 'Student + skill history', bkt_default: 'Original BKT', bkt_calibrated: 'Calibrated BKT', pfa: 'PFA / logistic', dkt: 'Small DKT' }
const metrics: Record<Metric, string> = { accuracy: 'Accuracy', roc_auc: 'ROC-AUC', log_loss: 'Log loss', brier: 'Brier score' }
const conditions: Record<string, string> = { balanced: 'Balanced', topic_only: 'Topic only', difficulty_only: 'Difficulty only', combined_no_bonus: 'Combined · no bonus', combined_bonus_012: 'Bonus 0.12', combined_bonus_025: 'Bonus 0.25', combined_bonus_050: 'Bonus 0.50', combined_bonus_075: 'Bonus 0.75' }
const fmt = (v: number) => v.toFixed(3)

export function ModelValidation() {
  const { data, loading, error, reload } = useAsync(() => request<Payload>('/api/model-validation'), [])
  const [metric, setMetric] = useState<Metric>('roc_auc')
  const [model, setModel] = useState('bkt_default')
  const [tracer, setTracer] = useState(0)
  if (loading) return <LoadingState label="Loading verified model-validation outputs…" />
  if (error || !data) return <ErrorState message={error ?? 'Validation outputs unavailable'} onRetry={reload} />
  const e = data.empirical; const p = e.preprocessing
  const selected = e.models.find(m => m.model === model) ?? e.models[0]
  const bars = e.models.map(m => ({ name: names[m.model] ?? m.model, value: m.test[metric] }))
  const ablation = data.synthetic.results.filter(r => r.tracer === tracer).map(r => ({ ...r, name: conditions[r.condition] ?? r.condition, delta: r.post_score_paired_delta.mean }))
  return <section aria-labelledby="model-validation-title" className="space-y-5">
    <Card><div className="flex items-center gap-2 text-accent-600"><ShieldCheck className="h-5 w-5" /><p className="eyebrow">Transparent research</p></div>
      <h2 id="model-validation-title" className="mt-2 text-xl font-semibold tracking-tight">Model Validation</h2>
      <p className="mt-2 max-w-3xl text-sm leading-relaxed text-charcoal-muted">How well do our models predict a later response? Explore measured results from an external mathematics dataset, then inspect the separate simulation study. Prediction accuracy does not show that a platform improves learning or SAT scores.</p>
      <div className="mt-4 rounded-xl bg-ink-50 p-4 text-sm"><strong>Currently deployed: {data.currentModel.version}</strong><p className="mt-1 text-charcoal-muted">{e.transfer_decision}</p><p className="mt-2 text-xs">Initial mastery {data.currentModel.parameters.p_init} · Learning {data.currentModel.parameters.p_learn} · Guess {data.currentModel.parameters.p_guess} · Slip {data.currentModel.parameters.p_slip}</p></div>
    </Card>
    <Card><CardHeader title="External learner data" eyebrow="Empirical · predictive validation" subtitle={e.dataset} />
      <p className="text-sm text-charcoal-muted">{p.attribution}. <a className="text-accent-700 underline" href={p.source} target="_blank" rel="noreferrer">Publisher and source</a> · <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank" rel="noreferrer" className="text-accent-700 underline">{p.license}</a>. Derived aggregates retain attribution and the same noncommercial, share-alike terms. Junyi Academy does not endorse MathMind.</p>
      <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3">{Object.entries(p.splits).map(([name, s]) => <div key={name} className="rounded-lg border border-line p-3"><p className="text-xs font-semibold uppercase text-charcoal-muted">{name}</p><p className="mt-1 font-semibold">{s.students.toLocaleString()} learners</p><p className="text-xs text-charcoal-muted">{s.interactions.toLocaleString()} interactions · {(s.positive_rate * 100).toFixed(1)}% correct</p></div>)}</div>
      <p className="mt-4 text-sm leading-relaxed text-charcoal-muted">Students never cross splits. Histories are chronological; each model predicts before seeing the response. Earlier responses of a held-out learner may update their history. Parameters use training data; tuning uses validation data.</p>
      <details className="mt-3 text-sm"><summary className="cursor-pointer font-medium">Preprocessing and exclusions</summary><p className="mt-2 text-charcoal-muted">{p.transformations} {p.outcome}</p><dl className="mt-3 grid gap-2 sm:grid-cols-2">{Object.entries(p.audit).map(([key, value]) => <div key={key} className="flex justify-between gap-3 border-b border-line py-1 text-xs"><dt>{key.replace(/_/g, ' ')}</dt><dd>{value.toLocaleString()}</dd></div>)}</dl></details>
      <div className="mt-4 flex flex-wrap gap-3 text-xs">{data.accessStatus.map(s => <p key={s.dataset} className="rounded-lg border border-line p-2"><strong>{s.dataset}:</strong> {s.status}</p>)}</div>
    </Card>
    <Card><CardHeader title="Compare prediction models" subtitle="Accuracy and ROC-AUC: higher is better. Log loss and Brier score: lower is better." />
      <label className="text-sm font-medium">Comparison metric<select className="ml-3 rounded-lg border border-line bg-white p-2" value={metric} onChange={e => setMetric(e.target.value as Metric)}>{Object.entries(metrics).map(([k, v]) => <option value={k} key={k}>{v}</option>)}</select></label>
      <div className="mt-4 h-80" role="img" aria-label={`${metrics[metric]} by model; exact values and confidence intervals follow in the table`}><ResponsiveContainer width="100%" height="100%"><BarChart data={bars} layout="vertical" margin={{ left: 0, right: 24 }}><CartesianGrid {...gridProps} horizontal={false} vertical /><XAxis {...axisProps} type="number" domain={[0, 'auto']} /><YAxis {...axisProps} dataKey="name" type="category" width={130} /><Tooltip contentStyle={tooltipContentStyle} formatter={(v: number) => fmt(v)} /><Bar dataKey="value" name={metrics[metric]} fill="#7c3aed" radius={[0, 4, 4, 0]} /></BarChart></ResponsiveContainer></div>
      <p className="mb-3 text-xs text-charcoal-muted">Student-cluster 95% intervals; 200 bootstrap resamples. On small screens, scroll the table horizontally. Timings describe local warm CPU inference.</p><div className="overflow-x-auto" tabIndex={0} role="region" aria-label="Scrollable empirical comparison table"><table className="w-full min-w-[680px] text-left text-xs"><caption className="sr-only">Held-out test estimates with 95% student-cluster bootstrap intervals ({e.bootstrap.replicates} replicates). Intervals are exploratory and exclude uncertainty from retraining.</caption><thead><tr><th className="p-2">Model</th>{Object.entries(metrics).map(([k, v]) => <th key={k} className="p-2">{v}</th>)}<th className="p-2">Predict / 1k</th></tr></thead><tbody>{e.models.map(m => <tr key={m.model} className="border-t border-line"><th className="p-2 font-medium">{names[m.model]}</th>{(Object.keys(metrics) as Metric[]).map(k => <td key={k} className="p-2">{fmt(m.test[k])}<span className="mt-1 block text-[10px] text-charcoal-muted">{fmt(m.ci95[k][0])}–{fmt(m.ci95[k][1])}</span></td>)}<td className="p-2">{(m.predict_seconds / p.splits.test.interactions * 1e6).toFixed(3)} ms</td></tr>)}</tbody></table></div>
    </Card>
    <Card><label className="text-sm font-medium">Inspect a model<select className="ml-3 max-w-full rounded-lg border border-line bg-white p-2" value={model} onChange={e => setModel(e.target.value)}>{e.models.map(m => <option key={m.model} value={m.model}>{names[m.model]}</option>)}</select></label>
      <div className="mt-5 grid gap-6 lg:grid-cols-2"><div><h3 className="mb-2 text-sm font-semibold">Calibration</h3><p className="mb-3 text-xs text-charcoal-muted">Predicted probability vs observed correctness. A calibrated model follows the diagonal. ECE: {fmt(selected.ece)}.</p><div className="h-64" role="img" aria-label="Calibration curve; the diagonal represents perfect calibration"><ResponsiveContainer><LineChart><CartesianGrid {...gridProps} /><XAxis {...axisProps} type="number" dataKey="predicted" domain={[0, 1]} /><YAxis {...axisProps} domain={[0, 1]} /><Tooltip contentStyle={tooltipContentStyle} formatter={(v: number) => fmt(v)} labelFormatter={(v) => typeof v === 'number' ? fmt(v) : String(v)} /><Line data={[{ predicted: 0, observed: 0 }, { predicted: 1, observed: 1 }]} dataKey="observed" stroke="#94a3b8" strokeDasharray="4 4" dot={false} name="Reference" /><Line data={selected.calibration} dataKey="observed" stroke="#7c3aed" name="Observed" /></LineChart></ResponsiveContainer></div><p className="text-center text-xs text-charcoal-muted">Predicted probability →</p></div>
      <div><h3 className="mb-2 text-sm font-semibold">ROC curve</h3><p className="mb-3 text-xs text-charcoal-muted">True positive rate against false positive rate across decision thresholds.</p><div className="h-64" role="img" aria-label="ROC curve"><ResponsiveContainer><LineChart data={selected.roc}><CartesianGrid {...gridProps} /><XAxis {...axisProps} dataKey="fpr" type="number" domain={[0, 1]} /><YAxis {...axisProps} domain={[0, 1]} /><Tooltip contentStyle={tooltipContentStyle} formatter={(v: number) => fmt(v)} labelFormatter={(v) => typeof v === 'number' ? fmt(v) : String(v)} /><Line dataKey="tpr" name="True positive rate" stroke="#7c3aed" dot={false} /></LineChart></ResponsiveContainer></div><p className="text-center text-xs text-charcoal-muted">False positive rate →</p></div></div>
      <details className="mt-4 text-sm"><summary className="cursor-pointer font-medium">Accessible calibration values</summary><ul className="mt-2 space-y-1 text-xs text-charcoal-muted">{selected.calibration.map((b, i) => <li key={i}>Predicted {fmt(b.predicted)} · Observed {fmt(b.observed)} · {b.count.toLocaleString()} responses</li>)}</ul></details>
    </Card>
    <Card><CardHeader title="Component and assumption ablations" eyebrow="Synthetic · not participant outcomes" icon={<FlaskConical className="h-4 w-4" />} subtitle={`${data.synthetic.replicates} paired simulation seeds · ${data.synthetic.learners_per_replicate} learners per seed · 60 practice attempts`} />
      <p className="mb-4 text-sm text-charcoal-muted">Each policy uses the same starting learners and random draws. Bonus conditions explicitly assume additional learning efficiency. The combined policy with no bonus isolates adaptivity without that assumption.</p>
      <label className="text-sm font-medium">Tracer sensitivity<select className="ml-3 rounded-lg border border-line bg-white p-2" value={tracer} onChange={e => setTracer(Number(e.target.value))}>{['Original defaults', 'Lower learning: 0.04', 'Higher learning: 0.20', 'Lower initial: 0.10', 'Higher initial: 0.50', 'Higher guess / slip'].map((n, i) => <option key={n} value={i}>{n}</option>)}</select></label>
      <p className="mt-4 text-xs text-charcoal-muted">Paired differences from balanced practice, with 95% intervals across simulation seeds. Scroll the table horizontally on small screens.</p><div className="mt-4 overflow-x-auto" tabIndex={0} role="region" aria-label="Scrollable synthetic ablation table"><table className="w-full min-w-[500px] text-left text-xs"><caption className="sr-only">Simulated post-assessment out of 20; paired differences from balanced practice with 95% Monte Carlo intervals across seeds.</caption><thead><tr><th className="p-2">Policy</th><th className="p-2">Post / 20</th><th className="p-2">Difference [95% CI]</th><th className="p-2">Mastery RMSE</th></tr></thead><tbody>{ablation.map(r => <tr key={r.condition} className="border-t border-line"><th className="p-2 font-medium">{r.name}</th><td className="p-2">{fmt(r.post_score)}</td><td className="p-2">{fmt(r.delta)} [{r.post_score_paired_delta.ci95.map(fmt).join(', ')}]</td><td className="p-2">{fmt(r.rmse)}</td></tr>)}</tbody></table></div>
      <div className="mt-4 h-72" role="img" aria-label="Simulated assessment difference from balanced practice, also listed in the table"><ResponsiveContainer><BarChart data={ablation} layout="vertical"><CartesianGrid {...gridProps} /><XAxis {...axisProps} type="number" /><YAxis {...axisProps} dataKey="name" type="category" width={140} /><Tooltip contentStyle={tooltipContentStyle} formatter={(v: number) => fmt(v)} labelFormatter={(v) => typeof v === 'number' ? fmt(v) : String(v)} /><Bar dataKey="delta" name="Marks / 20 difference" fill="#64748b" /></BarChart></ResponsiveContainer></div>
    </Card>
    <Card><CardHeader title="Limits and reproducibility" /><ul className="list-disc space-y-2 pl-5 text-sm text-charcoal-muted">{[...e.limitations, ...data.synthetic.limitations].map(l => <li key={l}>{l}</li>)}</ul>
      <p className="mt-4 text-sm text-charcoal-muted">{data.currentModel.recordPolicy} Actual MathMind participant outcomes remain in the separate consented research tools below.</p>
      <div className="mt-4 flex flex-wrap gap-4 text-sm"><a href="/model-validation/report.md" className="text-accent-700 underline">Methodology and findings</a><a href="/model-validation/results.json" download className="text-accent-700 underline">Download aggregate results</a><a href="https://github.com/isamdps6-glitch/mathmind-ai/tree/codex/empirical-model-validation/research/validation" target="_blank" rel="noreferrer" className="text-accent-700 underline">Reproducible scripts</a></div>
    </Card>
  </section>
}
