import { useEffect, useState } from 'react'
import api from '../../lib/api'

const STATUS_OPTIONS = [
  { value: 'STARTED', label: 'Started', color: 'bg-blue-100 text-blue-700' },
  { value: 'IN_PROGRESS', label: 'In Progress', color: 'bg-amber-100 text-amber-700' },
  { value: 'DONE', label: 'Done', color: 'bg-green-100 text-green-700' },
]

function StatusBadge({ status }) {
  const opt = STATUS_OPTIONS.find((o) => o.value === status)
  if (!opt) return null
  return (
    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${opt.color}`}>
      {opt.label}
    </span>
  )
}

export default function MyUpdates() {
  const [plans, setPlans] = useState([])          // all available plans
  const [selectedWeek, setSelectedWeek] = useState(null) // currently viewed week number
  const [subs, setSubs] = useState([])            // all submissions
  const [taskStatuses, setTaskStatuses] = useState({})
  const [updatingTask, setUpdatingTask] = useState(null)
  const [form, setForm] = useState({
    task_id: '',
    submitted_for: new Date().toISOString().slice(0, 10),
    content: '', blockers: '',
  })
  const [msg, setMsg] = useState('')
  const [loading, setLoading] = useState(true)
  const [err, setErr] = useState('')

  async function load() {
    setLoading(true)
    setErr('')
    try {
      const [plansRes, subsRes, tsRes] = await Promise.all([
        api.get('/plans'),
        api.get('/submissions'),
        api.get('/task-status'),
      ])
      const allPlans = plansRes.data
      setPlans(allPlans)
      setSubs(subsRes.data)
      const map = {}
      for (const t of tsRes.data) map[t.task_id] = t.status
      setTaskStatuses(map)

      // Default to the highest available week
      if (allPlans.length > 0 && selectedWeek === null) {
        setSelectedWeek(allPlans[allPlans.length - 1].week_number)
      }
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed to load. Check your batch and tech stack assignment.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const plan = plans.find((p) => p.week_number === selectedWeek) || null
  const weekSubs = subs.filter((s) => s.week_number === selectedWeek)

  async function updateTaskStatus(taskId, status) {
    setUpdatingTask(taskId)
    try {
      await api.post('/task-status', { task_id: taskId, status })
      setTaskStatuses((prev) => ({ ...prev, [taskId]: status }))
    } catch (_) {}
    finally { setUpdatingTask(null) }
  }

  async function submit(e) {
    e.preventDefault()
    setMsg('')
    if (!plan) { setMsg('No plan for this week.'); return }
    try {
      await api.post('/submissions', {
        task_id: form.task_id || null,
        week_number: plan.week_number,
        submitted_for: form.submitted_for,
        content: form.content,
        blockers: form.blockers || null,
      })
      setMsg('Saved!')
      setForm({ ...form, content: '', blockers: '' })
      load()
    } catch (e) {
      setMsg(e.response?.data?.detail || 'Failed to submit')
    }
  }

  function taskTitle(id) {
    return plan?.tasks?.find((t) => t.id === id)?.title || '—'
  }

  if (loading) return <div className="text-slate-500 p-6">Loading…</div>

  if (err) return (
    <div className="card border-l-4 border-rose-400 bg-rose-50 max-w-xl">
      <p className="text-sm text-rose-700 font-medium">{err}</p>
      <p className="text-xs text-rose-500 mt-1">Make sure you are assigned to a batch with a tech stack.</p>
    </div>
  )

  if (plans.length === 0) return (
    <div className="card text-center py-12 max-w-xl">
      <div className="text-4xl mb-3">📭</div>
      <p className="text-slate-600 font-medium">No weekly plans released yet.</p>
      <p className="text-sm text-slate-400 mt-1">Your TL will publish plans as each week begins.</p>
    </div>
  )

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">My Daily Updates</h1>
        <span className="text-sm text-slate-500">{plans.length} week{plans.length !== 1 ? 's' : ''} available</span>
      </div>

      {/* Week Navigator */}
      <div className="flex items-center gap-2 flex-wrap">
        {plans.map((p) => (
          <button
            key={p.week_number}
            onClick={() => setSelectedWeek(p.week_number)}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition border ${
              selectedWeek === p.week_number
                ? 'bg-brand-600 text-white border-brand-600'
                : 'bg-white text-slate-600 border-slate-200 hover:border-brand-400'
            }`}
          >
            Week {p.week_number}
          </button>
        ))}
      </div>

      {plan ? (
        <>
          {/* Plan header */}
          <div className="card bg-gradient-to-br from-brand-50 to-blue-50 border border-brand-100">
            <div className="text-xs font-semibold text-brand-600 uppercase tracking-wide mb-1">
              Week {plan.week_number} · {plan.tech_stack}
            </div>
            <h2 className="font-bold text-lg text-slate-900">{plan.title}</h2>
            {plan.description && <p className="text-sm text-slate-600 mt-1">{plan.description}</p>}
          </div>

          {/* Task Progress */}
          {plan.tasks?.length > 0 && (
            <div className="card max-w-2xl">
              <h2 className="font-semibold mb-3">Task Progress</h2>
              <p className="text-xs text-slate-500 mb-3">Mark your progress on each task</p>
              <ul className="space-y-2">
                {plan.tasks.map((t) => (
                  <li key={t.id} className="flex items-center justify-between gap-3 py-1.5 border-b border-slate-100 last:border-0">
                    <div className="flex-1 min-w-0">
                      {t.day_index && (
                        <span className="text-xs text-slate-400 mr-1">Day {t.day_index} ·</span>
                      )}
                      <span className="text-sm">{t.title}</span>
                      {t.description && (
                        <p className="text-xs text-slate-400 mt-0.5">{t.description}</p>
                      )}
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      {taskStatuses[t.id] && <StatusBadge status={taskStatuses[t.id]} />}
                      <select
                        className="text-xs border border-slate-200 rounded px-1.5 py-1 bg-white focus:outline-none focus:ring-1 focus:ring-brand-500"
                        value={taskStatuses[t.id] || ''}
                        disabled={updatingTask === t.id}
                        onChange={(e) => e.target.value && updateTaskStatus(t.id, e.target.value)}
                      >
                        <option value="">— mark —</option>
                        {STATUS_OPTIONS.map((o) => (
                          <option key={o.value} value={o.value}>{o.label}</option>
                        ))}
                      </select>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Submit Update Form */}
          <form onSubmit={submit} className="card max-w-2xl space-y-4">
            <h2 className="font-semibold">Submit update for Week {plan.week_number}</h2>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">Task (optional)</label>
                <select className="input" value={form.task_id}
                        onChange={(e) => setForm({ ...form, task_id: e.target.value })}>
                  <option value="">— General —</option>
                  {plan.tasks?.map((t) => <option key={t.id} value={t.id}>{t.title}</option>)}
                </select>
              </div>
              <div>
                <label className="label">Date</label>
                <input type="date" className="input" required value={form.submitted_for}
                       onChange={(e) => setForm({ ...form, submitted_for: e.target.value })} />
              </div>
            </div>

            <div>
              <label className="label">What did you work on?</label>
              <textarea className="input" rows="4" required value={form.content}
                        onChange={(e) => setForm({ ...form, content: e.target.value })} />
            </div>
            <div>
              <label className="label">Blockers (if any)</label>
              <textarea className="input" rows="2" value={form.blockers}
                        onChange={(e) => setForm({ ...form, blockers: e.target.value })} />
            </div>

            {msg && (
              <div className={`text-sm rounded p-2 border ${msg === 'Saved!' ? 'bg-emerald-50 border-emerald-200 text-emerald-700' : 'bg-slate-50 border-slate-200 text-slate-700'}`}>
                {msg}
              </div>
            )}
            <button type="submit" className="btn-primary">Submit update</button>
          </form>

          {/* Past Updates for this week */}
          <div>
            <h2 className="font-semibold mb-3">
              Week {plan.week_number} updates
              {weekSubs.length > 0 && <span className="ml-2 text-xs text-slate-400">({weekSubs.length} entries)</span>}
            </h2>
            <div className="space-y-3">
              {weekSubs.length === 0 && (
                <div className="text-sm text-slate-500">No updates submitted for this week yet.</div>
              )}
              {weekSubs.map((s) => (
                <div key={s.id} className="card">
                  <div className="flex justify-between text-xs text-slate-500 mb-2">
                    <span>{s.submitted_for}</span>
                    {s.task_id && <span className="text-brand-600">{taskTitle(s.task_id)}</span>}
                  </div>
                  <div className="text-sm whitespace-pre-wrap">{s.content}</div>
                  {s.blockers && (
                    <div className="mt-2 text-sm bg-amber-50 border-l-2 border-amber-300 p-2">
                      <strong className="text-amber-800">Blockers: </strong>{s.blockers}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </>
      ) : (
        <div className="card text-center py-8 text-slate-500 text-sm">
          No plan found for Week {selectedWeek}.
        </div>
      )}
    </div>
  )
}
