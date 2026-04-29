import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../../lib/api'

const BLANK = {
  name: '', district: '', tech_stack: '',
  start_date: new Date().toISOString().slice(0, 10),
  duration_weeks: 8, tl_id: '',
}

export default function BatchManagement() {
  const navigate = useNavigate()
  const [batches, setBatches] = useState([])
  const [tls, setTls] = useState([])
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState(BLANK)
  const [err, setErr] = useState('')

  const [editingId, setEditingId] = useState(null)
  const [editForm, setEditForm] = useState({})
  const [deleteConfirm, setDeleteConfirm] = useState(null) // batch id pending confirm

  async function load() {
    const [b, t] = await Promise.all([
      api.get('/batches'),
      api.get('/users', { params: { role: 'TECHNICAL_LEAD' } }),
    ])
    setBatches(b.data)
    setTls(t.data)
  }
  useEffect(() => { load() }, [])

  async function create(e) {
    e.preventDefault()
    setErr('')
    try {
      await api.post('/batches', { ...form, tl_id: form.tl_id || null })
      setShowCreate(false)
      setForm(BLANK)
      load()
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed')
    }
  }

  function startEdit(b) {
    setEditingId(b.id)
    setEditForm({
      name: b.name,
      district: b.district,
      tech_stack: b.tech_stack,
      start_date: b.start_date,
      duration_weeks: b.duration_weeks,
      tl_id: b.tl_id || '',
    })
  }

  async function saveEdit(id) {
    try {
      await api.patch(`/batches/${id}`, {
        ...editForm,
        tl_id: editForm.tl_id || null,
      })
      setEditingId(null)
      load()
    } catch (e) {
      alert(e.response?.data?.detail || 'Failed to save')
    }
  }

  async function deleteBatch(id, force = false) {
    try {
      await api.delete(`/batches/${id}${force ? '?force=true' : ''}`)
      setDeleteConfirm(null)
      load()
    } catch (e) {
      const detail = e.response?.data?.detail || ''
      if (!force && detail.includes('force=true')) {
        // Has interns — ask for force confirm
        setDeleteConfirm({ id, force: true, detail })
      } else {
        alert(detail || 'Failed to delete')
        setDeleteConfirm(null)
      }
    }
  }

  const DISTRICTS = [...new Set(batches.map((b) => b.district).filter(Boolean))]

  return (
    <div className="space-y-6">
      {/* Hero */}
      <div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-blue-900 text-white p-10 shadow-2xl overflow-hidden relative">
        <div className="absolute inset-0 opacity-10">
          <svg viewBox="0 0 400 200" className="w-full h-full">
            <circle cx="60" cy="60" r="30" fill="white"/><circle cx="320" cy="90" r="38" fill="white" opacity="0.6"/>
          </svg>
        </div>
        <div className="relative z-10 flex justify-between items-start gap-6">
          <div>
            <div className="inline-block px-3 py-1 bg-white/20 backdrop-blur rounded-full text-xs font-semibold uppercase tracking-wider mb-2">📚 Batch Management</div>
            <h1 className="text-4xl font-bold mt-2">Create & Configure Batches</h1>
            <p className="text-sm opacity-90 mt-2">Launch cohorts, assign TLs, and manage active batches.</p>
          </div>
          <button className="bg-white text-brand-700 hover:bg-blue-50 font-bold px-5 py-2.5 rounded-xl transition whitespace-nowrap"
                  onClick={() => setShowCreate(!showCreate)}>
            {showCreate ? '✕ Close' : '✨ New Batch'}
          </button>
        </div>
      </div>

      {/* Create form */}
      {showCreate && (
        <form onSubmit={create} className="card max-w-3xl space-y-4 border-2 border-brand-200">
          <h3 className="font-bold text-lg">New Batch</h3>
          <BatchFields form={form} setForm={setForm} tls={tls} />
          {err && <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded p-2">{err}</div>}
          <div className="flex gap-3">
            <button className="btn-primary flex-1" type="submit">Create Batch</button>
            <button className="btn-ghost flex-1" type="button" onClick={() => setShowCreate(false)}>Cancel</button>
          </div>
        </form>
      )}

      {/* Delete confirm overlay */}
      {deleteConfirm && (
        <div className="card max-w-lg border-2 border-red-300 bg-red-50 space-y-3">
          <h3 className="font-bold text-red-800">⚠️ Confirm Delete</h3>
          <p className="text-sm text-red-700">{deleteConfirm.detail}</p>
          <div className="flex gap-3">
            <button className="btn-danger flex-1" onClick={() => deleteBatch(deleteConfirm.id, true)}>
              Yes, delete & unassign interns
            </button>
            <button className="btn-ghost flex-1" onClick={() => setDeleteConfirm(null)}>Cancel</button>
          </div>
        </div>
      )}

      {/* Batches table */}
      <div className="card">
        <h2 className="font-semibold mb-4">All Batches ({batches.length})</h2>
        <div className="overflow-x-auto">
          <table className="table">
            <thead className="bg-slate-50">
              <tr>
                <th className="th">Batch Name</th>
                <th className="th">District</th>
                <th className="th">Stack</th>
                <th className="th">Start Date</th>
                <th className="th">Weeks</th>
                <th className="th">TL</th>
                <th className="th">Progress</th>
                <th className="th">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {batches.map((b) => (
                <tr key={b.id}>
                  {editingId === b.id ? (
                    <td className="td" colSpan={7}>
                      <div className="space-y-3 py-2">
                        <BatchFields form={editForm} setForm={setEditForm} tls={tls} />
                        <div className="flex gap-2">
                          <button className="btn-primary text-sm py-1.5 px-4" onClick={() => saveEdit(b.id)}>Save</button>
                          <button className="btn-ghost text-sm py-1.5 px-4" onClick={() => setEditingId(null)}>Cancel</button>
                        </div>
                      </div>
                    </td>
                  ) : (
                    <>
                      <td className="td font-semibold text-slate-900 cursor-pointer hover:text-brand-700"
                          onClick={() => navigate(`/batches/${b.id}`)}>{b.name}</td>
                      <td className="td">
                        <span className="badge bg-amber-100 text-amber-800">{b.district}</span>
                      </td>
                      <td className="td"><span className="badge-blue">{b.tech_stack}</span></td>
                      <td className="td text-slate-600">{b.start_date}</td>
                      <td className="td">{b.duration_weeks}w</td>
                      <td className="td text-sm">
                        {b.tl_id ? tls.find((t) => t.id === b.tl_id)?.name || '—' : <span className="badge-amber">Unassigned</span>}
                      </td>
                      <td className="td">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-semibold">{b.current_week}/{b.duration_weeks}</span>
                          <div className="w-16 h-1.5 bg-slate-200 rounded-full overflow-hidden">
                            <div className="h-full bg-brand-500 rounded-full"
                                 style={{ width: `${(b.current_week / b.duration_weeks) * 100}%` }} />
                          </div>
                        </div>
                      </td>
                    </>
                  )}
                  {editingId !== b.id && (
                    <td className="td whitespace-nowrap space-x-3">
                      <button onClick={() => startEdit(b)} className="text-xs text-brand-600 hover:underline">Edit</button>
                      <button onClick={() => deleteBatch(b.id)} className="text-xs text-red-600 hover:underline">Delete</button>
                    </td>
                  )}
                </tr>
              ))}
              {batches.length === 0 && (
                <tr><td colSpan={8} className="td text-center text-slate-500 py-8">No batches yet.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function BatchFields({ form, setForm, tls }) {
  return (
    <div className="grid grid-cols-2 gap-4">
      <div>
        <label className="label">Batch Name</label>
        <input className="input" required value={form.name} placeholder="e.g. Guntur Cohort 2026"
               onChange={(e) => setForm({ ...form, name: e.target.value })} />
      </div>
      <div>
        <label className="label">District</label>
        <input className="input" required value={form.district} placeholder="e.g. Guntur"
               onChange={(e) => setForm({ ...form, district: e.target.value })} />
      </div>
      <div>
        <label className="label">Tech Stack</label>
        <input className="input" required value={form.tech_stack}
               onChange={(e) => setForm({ ...form, tech_stack: e.target.value })} />
      </div>
      <div>
        <label className="label">Start Date</label>
        <input type="date" className="input" required value={form.start_date}
               onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
      </div>
      <div>
        <label className="label">Duration (weeks)</label>
        <input type="number" min="1" max="52" className="input" value={form.duration_weeks}
               onChange={(e) => setForm({ ...form, duration_weeks: parseInt(e.target.value) })} />
      </div>
      <div>
        <label className="label">Tech Lead (optional)</label>
        <select className="input" value={form.tl_id}
                onChange={(e) => setForm({ ...form, tl_id: e.target.value })}>
          <option value="">None</option>
          {tls.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
        </select>
      </div>
    </div>
  )
}
