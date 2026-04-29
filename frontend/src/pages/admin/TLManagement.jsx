import { useEffect, useState } from 'react'
import api from '../../lib/api'

export default function TLManagement() {
  const [tls, setTls] = useState([])
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ name: '', email: '' })
  const [editingId, setEditingId] = useState(null)
  const [editForm, setEditForm] = useState({ name: '', email: '' })
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)
  const [deleteConfirm, setDeleteConfirm] = useState(null)

  async function load() {
    const r = await api.get('/users', { params: { role: 'TECHNICAL_LEAD' } })
    setTls(r.data)
  }
  useEffect(() => { load() }, [])

  async function createTL(e) {
    e.preventDefault()
    setErr(''); setBusy(true)
    try {
      await api.post('/users/tl', form)
      setForm({ name: '', email: '' })
      setShowCreate(false)
      await load()
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed to create')
    } finally {
      setBusy(false)
    }
  }

  function startEdit(tl) {
    setEditingId(tl.id)
    setEditForm({ name: tl.name, email: tl.email })
  }

  async function saveEdit(id) {
    try {
      await api.patch(`/users/${id}`, editForm)
      setEditingId(null)
      await load()
    } catch (e) {
      alert(e.response?.data?.detail || 'Failed to save')
    }
  }

  async function deactivate(id) {
    if (!confirm('Deactivate this TL? They will no longer be able to log in.')) return
    await api.post(`/users/${id}/deactivate`)
    load()
  }

  async function reactivate(id) {
    await api.post(`/users/${id}/reactivate`)
    load()
  }

  async function sendReset(id) {
    await api.post(`/users/${id}/send-reset`)
    alert('Reset link sent (check server logs in dev)')
  }

  async function hardDelete(id) {
    try {
      await api.delete(`/users/${id}?force=true`)
      setDeleteConfirm(null)
      load()
    } catch (e) {
      alert(e.response?.data?.detail || 'Failed to delete')
      setDeleteConfirm(null)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Technical Leads</h1>
          <p className="text-sm text-slate-500 mt-1">Create, edit, and manage TL accounts.</p>
        </div>
        <button className="btn-primary" onClick={() => setShowCreate(!showCreate)}>
          {showCreate ? 'Cancel' : '+ New TL'}
        </button>
      </div>

      {deleteConfirm && (
        <div className="card max-w-lg border-2 border-red-300 bg-red-50 space-y-3">
          <h3 className="font-bold text-red-800">⚠️ Permanently Delete TL?</h3>
          <p className="text-sm text-red-700">
            This will permanently delete <strong>{deleteConfirm.name}</strong> and cannot be undone.
            Their batches will remain but will have no TL assigned.
          </p>
          <div className="flex gap-3">
            <button className="btn-danger flex-1" onClick={() => hardDelete(deleteConfirm.id)}>
              Yes, permanently delete
            </button>
            <button className="btn-ghost flex-1" onClick={() => setDeleteConfirm(null)}>Cancel</button>
          </div>
        </div>
      )}

      {showCreate && (
        <form onSubmit={createTL} className="card max-w-lg space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Name</label>
              <input className="input" required value={form.name}
                     onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </div>
            <div>
              <label className="label">Email</label>
              <input type="email" className="input" required value={form.email}
                     onChange={(e) => setForm({ ...form, email: e.target.value })} />
            </div>
          </div>
          {err && <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded p-2">{err}</div>}
          <p className="text-xs text-slate-500">
            An activation link will be sent. The TL sets their own password on first login.
          </p>
          <button type="submit" disabled={busy} className="btn-primary">
            {busy ? 'Creating…' : 'Create & send activation'}
          </button>
        </form>
      )}

      <div className="card">
        <div className="overflow-x-auto">
          <table className="table">
            <thead className="bg-slate-50">
              <tr>
                <th className="th">Name</th>
                <th className="th">Email</th>
                <th className="th">Status</th>
                <th className="th">Last Login</th>
                <th className="th">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {tls.map((u) => (
                <tr key={u.id}>
                  <td className="td">
                    {editingId === u.id ? (
                      <input className="input !w-40" value={editForm.name}
                             onChange={(e) => setEditForm({ ...editForm, name: e.target.value })} />
                    ) : <span className="font-medium">{u.name}</span>}
                  </td>
                  <td className="td">
                    {editingId === u.id ? (
                      <input type="email" className="input !w-56" value={editForm.email}
                             onChange={(e) => setEditForm({ ...editForm, email: e.target.value })} />
                    ) : u.email}
                  </td>
                  <td className="td"><StatusBadge s={u.status} /></td>
                  <td className="td text-slate-500">
                    {u.last_login_at ? new Date(u.last_login_at).toLocaleString() : '—'}
                  </td>
                  <td className="td space-x-2 whitespace-nowrap">
                    {editingId === u.id ? (
                      <>
                        <button onClick={() => saveEdit(u.id)} className="text-xs text-emerald-700 hover:underline">Save</button>
                        <button onClick={() => setEditingId(null)} className="text-xs text-slate-500 hover:underline">Cancel</button>
                      </>
                    ) : (
                      <>
                        <button onClick={() => startEdit(u)} className="text-xs text-brand-600 hover:underline">Edit</button>
                        <button onClick={() => sendReset(u.id)} className="text-xs text-brand-600 hover:underline">Send reset</button>
                        {u.status === 'DEACTIVATED' ? (
                          <button onClick={() => reactivate(u.id)} className="text-xs text-emerald-700 hover:underline">Reactivate</button>
                        ) : (
                          <button onClick={() => deactivate(u.id)} className="text-xs text-red-600 hover:underline">Deactivate</button>
                        )}
                        <button onClick={() => setDeleteConfirm({ id: u.id, name: u.name })} className="text-xs text-red-700 hover:underline font-semibold">Delete</button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
              {tls.length === 0 && (
                <tr><td colSpan={5} className="td text-center text-slate-500">No TLs yet.</td></tr>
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
