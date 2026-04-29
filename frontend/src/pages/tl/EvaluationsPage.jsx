import { useEffect, useState } from 'react'
import api from '../../lib/api'

export default function EvaluationsPage() {
  const [interns, setInterns] = useState([])
  const [evals, setEvals] = useState([])
  const [criteriaMap, setCriteriaMap] = useState({}) // tech_stack -> criteria[]
  const [form, setForm] = useState({ intern_id: '', week_number: 1, tl_score: 3, feedback: '' })
  const [criteriaScores, setCriteriaScores] = useState({}) // criteria_id -> score string
  const [msg, setMsg] = useState('')

  async function load() {
    const [i, e] = await Promise.all([
      api.get('/users', { params: { role: 'INTERN', status: 'ACTIVE' } }),
      api.get('/evaluations'),
    ])
    setInterns(i.data)
    setEvals(e.data)

    // Fetch criteria for all unique stacks
    const stacks = [...new Set(i.data.map((x) => x.tech_stack).filter(Boolean))]
    const entries = await Promise.all(
      stacks.map((s) => api.get('/assessment-criteria', { params: { tech_stack: s } }).then((r) => [s, r.data]))
    )
    setCriteriaMap(Object.fromEntries(entries))
  }

  useEffect(() => { load() }, [])

  // Reset criteria scores when intern changes
  useEffect(() => {
    setCriteriaScores({})
  }, [form.intern_id])

  function selectedIntern() {
    return interns.find((i) => i.id === form.intern_id)
  }

  function activeCriteria() {
    const intern = selectedIntern()
    if (!intern?.tech_stack) return []
    return criteriaMap[intern.tech_stack] || []
  }

  function hasCriteria() {
    return activeCriteria().length > 0
  }

  function criteriaComplete() {
    return activeCriteria().every((c) => criteriaScores[c.id] !== undefined && criteriaScores[c.id] !== '')
  }

  // Preview: normalised tl_score from criteria inputs
  function previewTLScore() {
    const clist = activeCriteria()
    if (!clist.length) return null
    const totalMax = clist.reduce((s, c) => s + c.max_points, 0)
    const rawSum = clist.reduce((s, c) => s + (parseFloat(criteriaScores[c.id]) || 0), 0)
    return totalMax > 0 ? Math.min((rawSum / totalMax) * 4, 4).toFixed(2) : null
  }

  async function submit(e) {
    e.preventDefault()
    setMsg('')
    try {
      const body = {
        intern_id: form.intern_id,
        week_number: parseInt(form.week_number),
        feedback: form.feedback || null,
      }

      if (hasCriteria()) {
        body.criteria_scores = activeCriteria().map((c) => ({
          criteria_id: c.id,
          score: parseFloat(criteriaScores[c.id] || 0),
        }))
      } else {
        body.tl_score = parseFloat(form.tl_score)
      }

      await api.post('/evaluations', body)
      setMsg('Saved.')
      setCriteriaScores({})
      setForm({ ...form, feedback: '', tl_score: 3 })
      load()
    } catch (err) {
      setMsg(err.response?.data?.detail || 'Failed')
    }
  }

  function internName(id) {
    return interns.find((i) => i.id === id)?.name || id?.slice(0, 8)
  }

  const tlPreview = previewTLScore()

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Weekly Evaluations</h1>

      <form onSubmit={submit} className="card max-w-3xl space-y-4">
        <h2 className="font-semibold">New evaluation</h2>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Intern</label>
            <select className="input" required value={form.intern_id}
                    onChange={(e) => setForm({ ...form, intern_id: e.target.value })}>
              <option value="">— Select —</option>
              {interns.map((i) => (
                <option key={i.id} value={i.id}>
                  {i.name}{i.tech_stack ? ` (${i.tech_stack})` : ''}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Week</label>
            <input type="number" min="1" max="8" className="input" required value={form.week_number}
                   onChange={(e) => setForm({ ...form, week_number: e.target.value })} />
          </div>
        </div>

        {/* Criteria-based scoring */}
        {form.intern_id && hasCriteria() && (
          <div className="rounded-lg border border-slate-200 p-4 space-y-3 bg-slate-50">
            <div className="flex justify-between items-center">
              <h3 className="text-sm font-semibold text-slate-700">
                Assessment Criteria — {selectedIntern()?.tech_stack}
              </h3>
              {tlPreview !== null && (
                <span className="text-xs bg-brand-50 border border-brand-200 text-brand-700 rounded px-2 py-0.5">
                  TL Score preview: <strong>{tlPreview} / 4</strong>
                </span>
              )}
            </div>
            <div className="space-y-2">
              {activeCriteria().map((c) => (
                <div key={c.id} className="flex items-center gap-3">
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-medium">{c.name}</div>
                    {c.description && (
                      <div className="text-xs text-slate-500">{c.description}</div>
                    )}
                  </div>
                  <div className="flex items-center gap-1.5 shrink-0">
                    <input
                      type="number"
                      min="0"
                      max={c.max_points}
                      step="0.1"
                      className="input w-20 text-center"
                      placeholder="0"
                      required
                      value={criteriaScores[c.id] ?? ''}
                      onChange={(ev) =>
                        setCriteriaScores((prev) => ({ ...prev, [c.id]: ev.target.value }))
                      }
                    />
                    <span className="text-xs text-slate-400 w-16">/ {c.max_points}</span>
                  </div>
                </div>
              ))}
            </div>
            <p className="text-xs text-slate-400">
              Scores are normalised to a 0–4 TL score and combined with attendance (0–0.5) and daily updates (0–0.5) for the total out of 5.
            </p>
          </div>
        )}

        {/* Fallback: no criteria defined */}
        {form.intern_id && !hasCriteria() && (
          <div>
            <label className="label">TL Score (0–4)</label>
            <input type="number" min="0" max="4" step="0.1" className="input max-w-xs" required
                   value={form.tl_score}
                   onChange={(e) => setForm({ ...form, tl_score: e.target.value })} />
            <p className="text-xs text-slate-400 mt-1">
              No assessment criteria defined for this stack yet. Go to Assessment Criteria to set them up.
            </p>
          </div>
        )}

        {!form.intern_id && (
          <p className="text-sm text-slate-400">Select an intern to see their stack's criteria.</p>
        )}

        <div>
          <label className="label">Feedback</label>
          <textarea className="input" rows="3" value={form.feedback}
                    onChange={(e) => setForm({ ...form, feedback: e.target.value })} />
        </div>

        <p className="text-xs text-slate-500">
          Final weekly score = TL score (0–4) + daily updates (0–0.5) + attendance (0–0.5), out of 5.
        </p>
        {msg && <div className="text-sm bg-slate-50 border border-slate-200 rounded p-2">{msg}</div>}
        <button type="submit" className="btn-primary">Save evaluation</button>
      </form>

      <div className="card">
        <h2 className="font-semibold mb-3">Recent evaluations</h2>
        <table className="table">
          <thead className="bg-slate-50">
            <tr>
              <th className="th">Intern</th>
              <th className="th">Week</th>
              <th className="th">TL Score</th>
              <th className="th">Criteria breakdown</th>
              <th className="th">Updates</th>
              <th className="th">Attendance</th>
              <th className="th">Total</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {evals.map((e) => (
              <tr key={e.id}>
                <td className="td font-medium">{internName(e.intern_id)}</td>
                <td className="td">{e.week_number}</td>
                <td className="td">{e.tl_score}</td>
                <td className="td">
                  {e.criteria_scores?.length > 0 ? (
                    <div className="space-y-0.5">
                      {e.criteria_scores.map((cs) => (
                        <div key={cs.criteria_id} className="text-xs text-slate-600 flex gap-1">
                          <span className="font-medium">{cs.criteria_name}:</span>
                          <span>{cs.score}/{cs.max_points}</span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <span className="text-xs text-slate-400">—</span>
                  )}
                </td>
                <td className="td">{e.daily_update_score}</td>
                <td className="td">{e.attendance_score}</td>
                <td className="td font-semibold">
                  <ScoreBadge score={e.weekly_score} />
                </td>
              </tr>
            ))}
            {evals.length === 0 && (
              <tr><td colSpan={7} className="td text-center text-slate-500">No evaluations yet.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function ScoreBadge({ score }) {
  if (score >= 4) return <span className="badge-green">{score}/5</span>
  if (score >= 3) return <span className="badge-amber">{score}/5</span>
  return <span className="badge-red">{score}/5</span>
}
