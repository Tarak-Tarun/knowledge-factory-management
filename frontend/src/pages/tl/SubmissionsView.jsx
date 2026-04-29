import { useEffect, useState } from 'react'
import api from '../../lib/api'

export default function SubmissionsView() {
  const [subs, setSubs] = useState([])
  const [interns, setInterns] = useState([])
  const [filters, setFilters] = useState({ intern_id: '', day: '', week_number: '' })

  async function loadInterns() {
    const r = await api.get('/users', { params: { role: 'INTERN' } })
    setInterns(r.data)
  }

  async function load() {
    const params = {}
    if (filters.intern_id) params.intern_id = filters.intern_id
    if (filters.day) params.day = filters.day
    if (filters.week_number) params.week_number = parseInt(filters.week_number)
    const r = await api.get('/submissions', { params })
    setSubs(r.data)
  }

  useEffect(() => { loadInterns() }, [])
  useEffect(() => { load() }, [filters])

  function internName(id) {
    return interns.find((i) => i.id === id)?.name || id?.slice(0, 8)
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Daily Updates</h1>

      <div className="card">
        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="label">Intern</label>
            <select className="input" value={filters.intern_id}
                    onChange={(e) => setFilters({ ...filters, intern_id: e.target.value })}>
              <option value="">All interns</option>
              {interns.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Date</label>
            <input type="date" className="input" value={filters.day}
                   onChange={(e) => setFilters({ ...filters, day: e.target.value })} />
          </div>
          <div>
            <label className="label">Week</label>
            <input type="number" min="1" max="8" className="input" value={filters.week_number}
                   onChange={(e) => setFilters({ ...filters, week_number: e.target.value })} />
          </div>
        </div>
      </div>

      <div className="space-y-3">
        {subs.length === 0 && (
          <div className="text-sm text-slate-500">No submissions match these filters.</div>
        )}
        {subs.map((s) => (
          <div key={s.id} className="card">
            <div className="flex justify-between items-start mb-2">
              <div>
                <div className="font-medium">{internName(s.intern_id)}</div>
                <div className="text-xs text-slate-500">
                  Week {s.week_number} • {s.submitted_for}
                </div>
              </div>
              <span className="badge-blue">Week {s.week_number}</span>
            </div>
            <div className="text-sm text-slate-700 whitespace-pre-wrap">{s.content}</div>
            {s.blockers && (
              <div className="mt-2 text-sm bg-amber-50 border-l-2 border-amber-300 p-2">
                <span className="font-medium text-amber-800">Blockers: </span>
                <span className="text-amber-900">{s.blockers}</span>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
