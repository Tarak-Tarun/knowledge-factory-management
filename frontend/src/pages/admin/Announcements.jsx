import { useEffect, useState } from 'react'
import api from '../../lib/api'

const KIND_LABELS = {
  ANNOUNCEMENT: { label: 'Announcement', color: 'bg-blue-100 text-blue-800', icon: '📣' },
  HACKATHON:    { label: 'Hackathon',    color: 'bg-purple-100 text-purple-800', icon: '🏆' },
  CAPSTONE:     { label: 'Capstone',     color: 'bg-emerald-100 text-emerald-800', icon: '🎓' },
  PLAN_CHANGE:  { label: 'Plan Change',  color: 'bg-amber-100 text-amber-800', icon: '✏️' },
}

export default function Announcements() {
  const [items, setItems] = useState([])
  const [districts, setDistricts] = useState([])
  const [stacks, setStacks] = useState([])
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({
    title: '', body: '', kind: 'ANNOUNCEMENT',
    target_district: '', target_tech_stack: '',
    starts_on: '', ends_on: '',
  })

  async function load() {
    const [a, b] = await Promise.all([
      api.get('/announcements'),
      api.get('/batches'),
    ])
    setItems(a.data)
    setDistricts([...new Set(b.data.map((x) => x.district))])
    setStacks([...new Set(b.data.map((x) => x.tech_stack))])
  }
  useEffect(() => { load() }, [])

  async function create(e) {
    e.preventDefault()
    try {
      const payload = { ...form }
      Object.keys(payload).forEach((k) => { if (payload[k] === '') payload[k] = null })
      await api.post('/announcements', payload)
      setShowCreate(false)
      setForm({ title: '', body: '', kind: 'ANNOUNCEMENT', target_district: '', target_tech_stack: '', starts_on: '', ends_on: '' })
      load()
    } catch (e) {
      alert(e.response?.data?.detail || 'Failed')
    }
  }

  async function remove(id) {
    if (!confirm('Delete this announcement?')) return
    await api.delete(`/announcements/${id}`)
    load()
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Announcements & Events</h1>
          <p className="text-sm text-slate-500 mt-1">Hackathons, capstone briefs, plan changes — broadcast to interns and TLs.</p>
        </div>
        <button className="btn-primary" onClick={() => setShowCreate(!showCreate)}>
          {showCreate ? 'Cancel' : '+ New'}
        </button>
      </div>

      {showCreate && (
        <form onSubmit={create} className="card max-w-3xl space-y-4">
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="label">Type</label>
              <select className="input" value={form.kind}
                      onChange={(e) => setForm({ ...form, kind: e.target.value })}>
                {Object.entries(KIND_LABELS).map(([k, v]) => (
                  <option key={k} value={k}>{v.icon} {v.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Target district</label>
              <select className="input" value={form.target_district}
                      onChange={(e) => setForm({ ...form, target_district: e.target.value })}>
                <option value="">All districts</option>
                {districts.map((d) => <option key={d} value={d}>{d}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Target stack</label>
              <select className="input" value={form.target_tech_stack}
                      onChange={(e) => setForm({ ...form, target_tech_stack: e.target.value })}>
                <option value="">All stacks</option>
                {stacks.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label className="label">Title</label>
            <input className="input" required value={form.title}
                   onChange={(e) => setForm({ ...form, title: e.target.value })} />
          </div>
          <div>
            <label className="label">Body</label>
            <textarea className="input" rows="4" required value={form.body}
                      onChange={(e) => setForm({ ...form, body: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Starts on (optional)</label>
              <input type="date" className="input" value={form.starts_on}
                     onChange={(e) => setForm({ ...form, starts_on: e.target.value })} />
            </div>
            <div>
              <label className="label">Ends on (optional)</label>
              <input type="date" className="input" value={form.ends_on}
                     onChange={(e) => setForm({ ...form, ends_on: e.target.value })} />
            </div>
          </div>
          <button className="btn-primary" type="submit">Publish</button>
        </form>
      )}

      <div className="grid gap-3">
        {items.map((a) => {
          const meta = KIND_LABELS[a.kind] || KIND_LABELS.ANNOUNCEMENT
          return (
            <div key={a.id} className="card">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-2">
                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${meta.color}`}>
                      {meta.icon} {meta.label}
                    </span>
                    {a.target_district && <span className="badge-slate">📍 {a.target_district}</span>}
                    {a.target_tech_stack && <span className="badge-slate">🛠 {a.target_tech_stack}</span>}
                    {a.starts_on && (
                      <span className="text-xs text-slate-500">
                        {a.starts_on}{a.ends_on && a.ends_on !== a.starts_on ? ` → ${a.ends_on}` : ''}
                      </span>
                    )}
                  </div>
                  <div className="font-semibold text-slate-900">{a.title}</div>
                  <div className="text-sm text-slate-600 mt-1 whitespace-pre-wrap">{a.body}</div>
                </div>
                <button onClick={() => remove(a.id)} className="text-xs text-red-600 hover:underline ml-4">Delete</button>
              </div>
            </div>
          )
        })}
        {items.length === 0 && <div className="text-sm text-slate-500">No announcements yet.</div>}
      </div>
    </div>
  )
}
