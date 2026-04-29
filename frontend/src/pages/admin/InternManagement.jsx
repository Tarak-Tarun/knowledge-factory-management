import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../lib/api'

const STATUS_LABELS = {
  ACTIVE: { label: 'Active', cls: 'bg-emerald-100 text-emerald-800' },
  INACTIVE: { label: 'Inactive', cls: 'bg-slate-100 text-slate-700' },
  PENDING_PASSWORD: { label: 'Pending Password', cls: 'bg-amber-100 text-amber-800' },
  DEACTIVATED: { label: 'Deactivated', cls: 'bg-rose-100 text-rose-800' },
}

export default function InternManagement() {
  const [interns, setInterns] = useState([])
  const [batches, setBatches] = useState([])
  const [loading, setLoading] = useState(true)
  const [err, setErr] = useState('')
  const [success, setSuccess] = useState('')

  const [statusFilter, setStatusFilter] = useState('')      // '' = all (excluding DEACTIVATED)
  const [batchFilter, setBatchFilter] = useState('')
  const [techFilter, setTechFilter] = useState('')
  const [search, setSearch] = useState('')

  const [selected, setSelected] = useState(() => new Set())
  const [busy, setBusy] = useState(false)

  async function load() {
    try {
      setLoading(true)
      const [u, b] = await Promise.all([
        api.get('/users', { params: { role: 'INTERN' } }),
        api.get('/batches'),
      ])
      // Exclude DEACTIVATED interns from this page (those live in Archive)
      const list = (u.data || []).filter(x => x.status !== 'DEACTIVATED')
      setInterns(list)
      setBatches(b.data || [])
      setErr('')
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed to load interns')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  function flash(msg) {
    setSuccess(msg)
    setTimeout(() => setSuccess(''), 3500)
  }

  // Derived data
  const batchById = useMemo(() => {
    const m = {}
    batches.forEach(b => { m[b.id] = b })
    return m
  }, [batches])

  const techStacks = useMemo(() => {
    return Array.from(new Set(interns.map(i => i.tech_stack).filter(Boolean))).sort()
  }, [interns])

  const filtered = useMemo(() => {
    return interns.filter(i => {
      if (statusFilter && i.status !== statusFilter) return false
      if (batchFilter && i.batch_id !== batchFilter) return false
      if (techFilter && i.tech_stack !== techFilter) return false
      if (search) {
        const q = search.toLowerCase()
        if (!i.name?.toLowerCase().includes(q) && !i.email?.toLowerCase().includes(q)) return false
      }
      return true
    })
  }, [interns, statusFilter, batchFilter, techFilter, search])

  const allFilteredIds = useMemo(() => filtered.map(i => i.id), [filtered])
  const allSelected = allFilteredIds.length > 0 && allFilteredIds.every(id => selected.has(id))
  const someSelected = !allSelected && allFilteredIds.some(id => selected.has(id))

  function toggleOne(id) {
    setSelected(prev => {
      const next = new Set(prev)
      next.has(id) ? next.delete(id) : next.add(id)
      return next
    })
  }

  function toggleAll() {
    setSelected(prev => {
      const next = new Set(prev)
      if (allSelected) {
        allFilteredIds.forEach(id => next.delete(id))
      } else {
        allFilteredIds.forEach(id => next.add(id))
      }
      return next
    })
  }

  function clearSelection() { setSelected(new Set()) }

  // Bulk actions
  async function bulkActivate() {
    const ids = Array.from(selected)
    if (!ids.length) return
    if (!confirm(`Activate ${ids.length} intern(s)? They will receive an activation email.`)) return
    try {
      setBusy(true)
      const res = await api.post('/users/activate', { user_ids: ids })
      flash(`✓ Activated ${res.data.count} intern(s)`)
      clearSelection()
      load()
    } catch (e) {
      setErr(e.response?.data?.detail || 'Bulk activate failed')
    } finally { setBusy(false) }
  }

  async function bulkDeactivate() {
    const ids = Array.from(selected)
    if (!ids.length) return
    if (!confirm(`Deactivate ${ids.length} intern(s)? They will be moved to Archive and cannot login.`)) return
    try {
      setBusy(true)
      const res = await api.post('/users/bulk-deactivate', { user_ids: ids })
      flash(`✓ Deactivated ${res.data.count} intern(s) — moved to Archive`)
      clearSelection()
      load()
    } catch (e) {
      setErr(e.response?.data?.detail || 'Bulk deactivate failed')
    } finally { setBusy(false) }
  }

  return (
    <div className="space-y-6">
      {/* Hero */}
      <div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white p-8 shadow-2xl relative overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <svg viewBox="0 0 400 200" className="w-full h-full">
            <circle cx="80" cy="60" r="40" fill="white"/>
            <circle cx="320" cy="140" r="50" fill="white"/>
          </svg>
        </div>
        <div className="relative z-10 flex items-center justify-between">
          <div>
            <h2 className="text-3xl font-bold">👥 Intern Management</h2>
            <p className="text-sm opacity-90 mt-2">
              Select multiple interns to activate or deactivate in bulk. Deactivated interns move to Archive.
            </p>
          </div>
          <Link
            to="/interns/archive"
            className="bg-white/20 hover:bg-white/30 backdrop-blur text-white font-bold px-5 py-3 rounded-lg transition flex items-center gap-2"
          >
            🗄️ View Archive
          </Link>
        </div>
      </div>

      {/* Messages */}
      {err && (
        <div className="card border-l-4 border-rose-400 bg-rose-50">
          <div className="text-sm text-rose-700 flex items-center justify-between">
            <span>{err}</span>
            <button onClick={() => setErr('')} className="text-rose-600 hover:text-rose-800 ml-4">✕</button>
          </div>
        </div>
      )}
      {success && (
        <div className="card border-l-4 border-emerald-400 bg-emerald-50">
          <div className="text-sm text-emerald-700">{success}</div>
        </div>
      )}

      {/* Stats Row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total', value: interns.length, color: 'bg-brand-50 text-brand-700 border-brand-200' },
          { label: 'Active', value: interns.filter(i => i.status === 'ACTIVE').length, color: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
          { label: 'Pending', value: interns.filter(i => i.status === 'PENDING_PASSWORD').length, color: 'bg-amber-50 text-amber-700 border-amber-200' },
          { label: 'Inactive', value: interns.filter(i => i.status === 'INACTIVE').length, color: 'bg-slate-50 text-slate-700 border-slate-200' },
        ].map(s => (
          <div key={s.label} className={`card border-l-4 ${s.color}`}>
            <div className="text-xs uppercase tracking-wider font-bold opacity-75">{s.label}</div>
            <div className="text-3xl font-black mt-1">{s.value}</div>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div className="card">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <div>
            <label className="text-xs font-bold text-slate-600 mb-1 block">Search</label>
            <input
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Name or email…"
              className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-brand-500"
            />
          </div>
          <div>
            <label className="text-xs font-bold text-slate-600 mb-1 block">Status</label>
            <select
              value={statusFilter}
              onChange={e => setStatusFilter(e.target.value)}
              className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-brand-500"
            >
              <option value="">All (active set)</option>
              <option value="ACTIVE">Active</option>
              <option value="PENDING_PASSWORD">Pending Password</option>
              <option value="INACTIVE">Inactive</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-bold text-slate-600 mb-1 block">Batch</label>
            <select
              value={batchFilter}
              onChange={e => setBatchFilter(e.target.value)}
              className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-brand-500"
            >
              <option value="">All Batches</option>
              {batches.map(b => (
                <option key={b.id} value={b.id}>{b.name} — {b.district}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-xs font-bold text-slate-600 mb-1 block">Tech Stack</label>
            <select
              value={techFilter}
              onChange={e => setTechFilter(e.target.value)}
              className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-brand-500"
            >
              <option value="">All Stacks</option>
              {techStacks.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
        </div>
      </div>

      {/* Bulk Action Bar */}
      <div className="card flex flex-wrap items-center justify-between gap-3 bg-gradient-to-r from-brand-50 to-blue-50 border-2 border-brand-200">
        <div className="flex items-center gap-3">
          <div className="text-sm font-semibold text-slate-700">
            {selected.size > 0
              ? <>✓ <span className="text-brand-700 font-bold">{selected.size}</span> selected</>
              : <>Select interns to perform bulk actions</>}
          </div>
          {selected.size > 0 && (
            <button
              onClick={clearSelection}
              className="text-xs text-slate-600 hover:text-slate-900 underline"
            >
              clear
            </button>
          )}
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            disabled={!selected.size || busy}
            onClick={bulkActivate}
            className="bg-emerald-600 hover:bg-emerald-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-bold px-4 py-2 rounded-lg transition"
          >
            ✓ Activate ({selected.size})
          </button>
          <button
            disabled={!selected.size || busy}
            onClick={bulkDeactivate}
            className="bg-rose-600 hover:bg-rose-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-bold px-4 py-2 rounded-lg transition"
          >
            🗄️ Deactivate → Archive ({selected.size})
          </button>
        </div>
      </div>

      {/* Table */}
      <div className="card overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gradient-to-r from-brand-50 to-blue-50 border-b-2 border-brand-200">
              <tr>
                <th className="px-4 py-3 text-left">
                  <input
                    type="checkbox"
                    checked={allSelected}
                    ref={el => { if (el) el.indeterminate = someSelected }}
                    onChange={toggleAll}
                    className="w-4 h-4 rounded border-slate-300 text-brand-600 focus:ring-brand-500 cursor-pointer"
                  />
                </th>
                <th className="px-4 py-3 text-left text-sm font-bold text-slate-700">Name</th>
                <th className="px-4 py-3 text-left text-sm font-bold text-slate-700">Email</th>
                <th className="px-4 py-3 text-left text-sm font-bold text-slate-700">Tech Stack</th>
                <th className="px-4 py-3 text-left text-sm font-bold text-slate-700">Batch</th>
                <th className="px-4 py-3 text-left text-sm font-bold text-slate-700">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading && (
                <tr><td colSpan={6} className="px-4 py-12 text-center text-slate-500">Loading…</td></tr>
              )}
              {!loading && filtered.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-4 py-12 text-center text-slate-500">
                    <div className="text-4xl mb-2">📭</div>
                    No interns match your filters.
                  </td>
                </tr>
              )}
              {!loading && filtered.map(i => {
                const isSel = selected.has(i.id)
                const sl = STATUS_LABELS[i.status] || { label: i.status, cls: 'bg-slate-100 text-slate-700' }
                const batch = batchById[i.batch_id]
                return (
                  <tr key={i.id} className={`transition ${isSel ? 'bg-brand-50' : 'hover:bg-slate-50'}`}>
                    <td className="px-4 py-3">
                      <input
                        type="checkbox"
                        checked={isSel}
                        onChange={() => toggleOne(i.id)}
                        className="w-4 h-4 rounded border-slate-300 text-brand-600 focus:ring-brand-500 cursor-pointer"
                      />
                    </td>
                    <td className="px-4 py-3 font-semibold text-slate-900">{i.name}</td>
                    <td className="px-4 py-3 text-sm text-slate-600">{i.email}</td>
                    <td className="px-4 py-3">
                      {i.tech_stack && (
                        <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                          {i.tech_stack}
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-sm text-slate-700">
                      {batch ? `${batch.name} — ${batch.district}` : '—'}
                    </td>
                    <td className="px-4 py-3">
                      <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold ${sl.cls}`}>
                        {sl.label}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Helper */}
      <div className="card border-l-4 border-brand-400 bg-brand-50">
        <h3 className="font-bold text-slate-900 mb-2">💡 How it works</h3>
        <ul className="text-sm text-slate-700 space-y-1.5">
          <li>✓ Use the checkboxes to select one or many interns</li>
          <li>✓ <span className="font-semibold">Activate</span> sends activation emails so interns can set their password</li>
          <li>✓ <span className="font-semibold">Deactivate → Archive</span> disables login and moves interns to the Archive page</li>
          <li>✓ From the Archive you can <span className="font-semibold">restore</span> interns or <span className="font-semibold">permanently delete</span> them</li>
        </ul>
      </div>
    </div>
  )
}
