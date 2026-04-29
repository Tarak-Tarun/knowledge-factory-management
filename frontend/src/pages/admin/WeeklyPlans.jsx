import { useEffect, useState } from 'react'
import api from '../../lib/api'

const blankPlan = {
  week_number: 1, tech_stack: '', title: '', description: '',
  tasks: [{ title: '', description: '', day_index: 1 }],
}

export default function WeeklyPlans() {
  const [plans, setPlans] = useState([])
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState(blankPlan)
  const [editingId, setEditingId] = useState(null)
  const [editForm, setEditForm] = useState(blankPlan)
  const [err, setErr] = useState('')
  const [activeStack, setActiveStack] = useState('All')

  async function load() {
    const r = await api.get('/plans')
    setPlans(r.data)
  }
  useEffect(() => { load() }, [])

  // Derive unique stacks from loaded plans
  const stacks = ['All', ...Array.from(new Set(plans.map((p) => p.tech_stack).filter(Boolean))).sort()]

  const filtered = activeStack === 'All' ? plans : plans.filter((p) => p.tech_stack === activeStack)

  // Group filtered plans by week number
  const byWeek = filtered.reduce((acc, p) => {
    acc[p.week_number] = acc[p.week_number] || []
    acc[p.week_number].push(p)
    return acc
  }, {})
  const weeks = Object.keys(byWeek).map(Number).sort((a, b) => a - b)

  function setTask(state, setter, i, key, value) {
    const tasks = [...state.tasks]
    tasks[i] = { ...tasks[i], [key]: value }
    setter({ ...state, tasks })
  }
  function addTask(state, setter) {
    setter({ ...state, tasks: [...state.tasks, { title: '', description: '', day_index: state.tasks.length + 1 }] })
  }
  function removeTask(state, setter, i) {
    setter({ ...state, tasks: state.tasks.filter((_, idx) => idx !== i) })
  }

  async function create(e) {
    e.preventDefault()
    setErr('')
    try {
      await api.post('/plans', {
        ...form,
        week_number: parseInt(form.week_number),
        tasks: form.tasks.filter((t) => t.title.trim()),
      })
      setShowCreate(false)
      setForm(blankPlan)
      load()
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed')
    }
  }

  function startEdit(p) {
    setEditingId(p.id)
    setEditForm({
      week_number: p.week_number,
      tech_stack: p.tech_stack,
      title: p.title,
      description: p.description || '',
      tasks: p.tasks?.length ? p.tasks.map((t) => ({
        title: t.title, description: t.description || '', day_index: t.day_index,
      })) : [{ title: '', description: '', day_index: 1 }],
    })
  }

  async function saveEdit(id) {
    try {
      await api.patch(`/plans/${id}`, {
        title: editForm.title,
        description: editForm.description,
        tasks: editForm.tasks.filter((t) => t.title.trim()),
      })
      setEditingId(null)
      load()
    } catch (e) {
      alert(e.response?.data?.detail || 'Failed to save')
    }
  }

  async function remove(id) {
    if (!confirm('Delete this plan?')) return
    await api.delete(`/plans/${id}`)
    load()
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Weekly Plans</h1>
          <p className="text-sm text-slate-500 mt-1">Curriculum per week, per tech stack.</p>
        </div>
        <button className="btn-primary" onClick={() => setShowCreate(!showCreate)}>
          {showCreate ? 'Cancel' : '+ New Plan'}
        </button>
      </div>

      {showCreate && (
        <form onSubmit={create} className="card max-w-3xl space-y-4">
          <PlanFormFields form={form} setForm={setForm}
                          onAddTask={() => addTask(form, setForm)}
                          onSetTask={(i, k, v) => setTask(form, setForm, i, k, v)}
                          onRemoveTask={(i) => removeTask(form, setForm, i)}
                          isCreate />
          {err && <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded p-2">{err}</div>}
          <button className="btn-primary" type="submit">Create plan</button>
        </form>
      )}

      {/* Stack filter tabs */}
      {stacks.length > 1 && (
        <div className="flex items-center gap-2 flex-wrap">
          {stacks.map((s) => {
            const count = s === 'All' ? plans.length : plans.filter((p) => p.tech_stack === s).length
            return (
              <button
                key={s}
                onClick={() => setActiveStack(s)}
                className={`px-4 py-1.5 rounded-full text-sm font-medium transition border ${
                  activeStack === s
                    ? 'bg-brand-600 text-white border-brand-600'
                    : 'bg-white text-slate-600 border-slate-200 hover:border-brand-400'
                }`}
              >
                {s}
                <span className={`ml-1.5 text-xs ${activeStack === s ? 'opacity-75' : 'text-slate-400'}`}>
                  ({count})
                </span>
              </button>
            )
          })}
        </div>
      )}

      {/* Plans grouped by week */}
      {weeks.length === 0 && (
        <div className="text-sm text-slate-500">
          {plans.length === 0 ? 'No plans yet.' : 'No plans for this stack.'}
        </div>
      )}

      {weeks.map((wk) => (
        <div key={wk}>
          <div className="flex items-center gap-3 mb-3">
            <span className="text-xs font-bold uppercase tracking-widest text-slate-400">Week {wk}</span>
            <div className="flex-1 h-px bg-slate-200" />
            <span className="text-xs text-slate-400">{byWeek[wk].length} plan{byWeek[wk].length !== 1 ? 's' : ''}</span>
          </div>

          <div className="grid gap-3">
            {byWeek[wk].map((p) => (
              <div key={p.id} className="card">
                {editingId === p.id ? (
                  <div className="space-y-4">
                    <PlanFormFields form={editForm} setForm={setEditForm}
                                    onAddTask={() => addTask(editForm, setEditForm)}
                                    onSetTask={(i, k, v) => setTask(editForm, setEditForm, i, k, v)}
                                    onRemoveTask={(i) => removeTask(editForm, setEditForm, i)}
                                    isCreate={false} />
                    <div className="flex gap-2">
                      <button onClick={() => saveEdit(p.id)} className="btn-primary">Save</button>
                      <button onClick={() => setEditingId(null)} className="btn-ghost">Cancel</button>
                    </div>
                  </div>
                ) : (
                  <>
                    <div className="flex justify-between items-start">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="badge-blue">Week {p.week_number}</span>
                          <span className="badge-slate">{p.tech_stack}</span>
                          <span className="text-xs text-slate-400">{p.tasks?.length || 0} tasks</span>
                        </div>
                        <div className="font-semibold text-lg">{p.title}</div>
                        {p.description && <div className="text-sm text-slate-500 mt-1">{p.description}</div>}
                      </div>
                      <div className="flex gap-2 shrink-0">
                        <button onClick={() => startEdit(p)} className="text-sm text-brand-600 hover:underline">Edit</button>
                        <button onClick={() => remove(p.id)} className="text-sm text-red-600 hover:underline">Delete</button>
                      </div>
                    </div>
                    {p.tasks?.length > 0 && (
                      <ul className="mt-3 text-sm space-y-1 border-t border-slate-100 pt-3">
                        {p.tasks.map((t) => (
                          <li key={t.id} className="flex gap-2">
                            {t.day_index && <span className="text-slate-400 w-12 shrink-0">Day {t.day_index}</span>}
                            <span>{t.title}</span>
                          </li>
                        ))}
                      </ul>
                    )}
                  </>
                )}
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}

function PlanFormFields({ form, setForm, onAddTask, onSetTask, onRemoveTask, isCreate }) {
  return (
    <>
      <div className="grid grid-cols-3 gap-4">
        <div>
          <label className="label">Week #</label>
          <input type="number" min="1" max="8" className="input" required disabled={!isCreate}
                 value={form.week_number}
                 onChange={(e) => setForm({ ...form, week_number: e.target.value })} />
        </div>
        <div className="col-span-2">
          <label className="label">Tech Stack</label>
          <input className="input" required disabled={!isCreate} value={form.tech_stack}
                 onChange={(e) => setForm({ ...form, tech_stack: e.target.value })} />
        </div>
      </div>
      <div>
        <label className="label">Title</label>
        <input className="input" required value={form.title}
               onChange={(e) => setForm({ ...form, title: e.target.value })} />
      </div>
      <div>
        <label className="label">Description</label>
        <textarea className="input" rows="2" value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })} />
      </div>
      <div>
        <div className="flex justify-between items-center mb-2">
          <label className="label !mb-0">Tasks</label>
          <button type="button" onClick={onAddTask} className="text-xs text-brand-600 hover:underline">
            + Add task
          </button>
        </div>
        <div className="space-y-2">
          {form.tasks.map((t, i) => (
            <div key={i} className="flex gap-2 items-start">
              <input type="number" min="1" max="6" className="input w-16" value={t.day_index || ''}
                     onChange={(e) => onSetTask(i, 'day_index', parseInt(e.target.value) || null)} />
              <input className="input flex-1" placeholder="Task title" value={t.title}
                     onChange={(e) => onSetTask(i, 'title', e.target.value)} />
              <button type="button" onClick={() => onRemoveTask(i)}
                      className="text-xs text-red-600 hover:underline px-2 self-center">Remove</button>
            </div>
          ))}
        </div>
      </div>
    </>
  )
}
