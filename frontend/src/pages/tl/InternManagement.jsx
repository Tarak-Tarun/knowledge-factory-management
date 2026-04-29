import { useEffect, useRef, useState } from 'react'
import api from '../../lib/api'

export default function InternManagement() {
  const [interns, setInterns] = useState([])
  const [batches, setBatches] = useState([])
  const [selected, setSelected] = useState(new Set())
  const [csvResult, setCsvResult] = useState(null)
  const [filterStatus, setFilterStatus] = useState('')
  const fileRef = useRef(null)

  async function load() {
    const params = filterStatus ? { role: 'INTERN', status: filterStatus } : { role: 'INTERN' }
    const [i, b] = await Promise.all([
      api.get('/users', { params }),
      api.get('/batches'),
    ])
    setInterns(i.data)
    setBatches(b.data)
  }
  useEffect(() => { load() }, [filterStatus])

  function toggle(id) {
    const next = new Set(selected)
    next.has(id) ? next.delete(id) : next.add(id)
    setSelected(next)
  }

  async function activateSelected() {
    if (selected.size === 0) return
    await api.post('/users/activate', { user_ids: [...selected] })
    setSelected(new Set())
    load()
  }

  async function uploadCsv(e) {
    const file = e.target.files[0]
    if (!file) return
    const fd = new FormData()
    fd.append('file', file)
    const r = await api.post('/users/interns/csv', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    setCsvResult(r.data)
    if (fileRef.current) fileRef.current.value = ''
    load()
  }

  function batchName(id) {
    return batches.find((b) => b.id === id)?.name || '—'
  }

  async function deactivate(id) {
    if (!confirm('Deactivate this intern? They will no longer be able to log in.')) return
    await api.post(`/users/${id}/deactivate`)
    load()
  }

  async function reactivate(id) {
    await api.post(`/users/${id}/reactivate`)
    load()
  }

  async function sendReset(id) {
    await api.post(`/users/${id}/send-reset`)
    alert('Password reset link sent (check server logs in dev)')
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Interns</h1>

      <div className="card space-y-3">
        <h2 className="font-semibold">Bulk upload via CSV</h2>
        <p className="text-sm text-slate-500">
          Required headers: <code className="bg-slate-100 px-1 py-0.5 rounded text-xs">name, email, tech_stack, batch_id</code>.
          New interns are created with INACTIVE status and must be activated.
        </p>
        <div className="text-xs text-slate-500 bg-slate-50 border border-slate-200 rounded p-2">
          <div className="font-medium mb-1">Your batch IDs:</div>
          {batches.length === 0 ? (
            <div>No batches assigned yet.</div>
          ) : batches.map((b) => (
            <div key={b.id}>{b.name} → <code>{b.id}</code></div>
          ))}
        </div>
        <input ref={fileRef} type="file" accept=".csv" onChange={uploadCsv} className="text-sm" />
        {csvResult && (
          <div className="text-sm bg-slate-50 border border-slate-200 rounded p-3">
            Created: <strong>{csvResult.created}</strong>, skipped duplicates: {csvResult.skipped_duplicates}
            {csvResult.errors?.length > 0 && (
              <ul className="mt-2 text-red-700 list-disc pl-5">
                {csvResult.errors.map((e, i) => <li key={i}>{e}</li>)}
              </ul>
            )}
          </div>
        )}
      </div>

      <div className="card">
        <div className="flex justify-between items-center mb-4">
          <div className="flex gap-3 items-center">
            <select className="input !w-auto" value={filterStatus}
                    onChange={(e) => setFilterStatus(e.target.value)}>
              <option value="">All statuses</option>
              <option value="INACTIVE">Inactive</option>
              <option value="PENDING_PASSWORD">Pending Password</option>
              <option value="ACTIVE">Active</option>
              <option value="DEACTIVATED">Deactivated</option>
            </select>
            <span className="text-sm text-slate-500">{interns.length} interns</span>
          </div>
          <button className="btn-primary" disabled={selected.size === 0} onClick={activateSelected}>
            Activate selected ({selected.size})
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="table">
            <thead className="bg-slate-50">
              <tr>
                <th className="th w-10"></th>
                <th className="th">Name</th>
                <th className="th">Email</th>
                <th className="th">Stack</th>
                <th className="th">Batch</th>
                <th className="th">Status</th>
                <th className="th">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {interns.map((u) => (
                <tr key={u.id}>
                  <td className="td">
                    {u.status === 'INACTIVE' && (
                      <input type="checkbox" checked={selected.has(u.id)}
                             onChange={() => toggle(u.id)} />
                    )}
                  </td>
                  <td className="td font-medium">{u.name}</td>
                  <td className="td">{u.email}</td>
                  <td className="td">{u.tech_stack}</td>
                  <td className="td">{batchName(u.batch_id)}</td>
                  <td className="td"><StatusBadge s={u.status} /></td>
                  <td className="td space-x-2 whitespace-nowrap">
                    {u.status === 'DEACTIVATED' ? (
                      <button onClick={() => reactivate(u.id)} className="text-xs text-emerald-700 hover:underline">Reactivate</button>
                    ) : (
                      <button onClick={() => deactivate(u.id)} className="text-xs text-red-600 hover:underline">Deactivate</button>
                    )}
                    <button onClick={() => sendReset(u.id)} className="text-xs text-brand-600 hover:underline">Send reset</button>
                  </td>
                </tr>
              ))}
              {interns.length === 0 && (
                <tr><td colSpan={7} className="td text-center text-slate-500">No interns.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function StatusBadge({ s }) {
  const map = {
    ACTIVE: 'badge-green',
    PENDING_PASSWORD: 'badge-amber',
    INACTIVE: 'badge-slate',
    DEACTIVATED: 'badge-red',
  }
  return <span className={map[s] || 'badge-slate'}>{s.replace('_', ' ')}</span>
}
