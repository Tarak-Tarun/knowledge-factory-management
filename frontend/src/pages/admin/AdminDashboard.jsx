import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import api from '../../lib/api'

export default function AdminDashboard() {
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [batches, setBatches] = useState([])
  const [filters, setFilters] = useState({ district: '', batch_id: '', start_after: '', start_before: '' })
  const [err, setErr] = useState('')

  async function load() {
    try {
      const params = {}
      Object.entries(filters).forEach(([k, v]) => { if (v) params[k] = v })
      const [d, b] = await Promise.all([
        api.get('/dashboard/admin', { params }),
        api.get('/batches'),
      ])
      setData(d.data)
      setBatches(b.data)
    } catch (e) {
      setErr(e.message)
    }
  }
  useEffect(() => { load() }, [filters])

  if (err) return <div className="text-red-600">{err}</div>
  if (!data) return <div className="text-slate-500">Loading…</div>

  const placement = data.placement_summary || {}
  const districts = [...new Set(batches.map((b) => b.district))]
  const totalPlacement = Object.values(placement).reduce((a, b) => a + b, 0) || 1

  return (
    <div className="space-y-6">
      {/* Hero header with CoastalSeven branding */}
      <div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white p-12 shadow-2xl overflow-hidden relative">
        {/* CoastalSeven teal to navy gradient */}
        <div className="absolute inset-0 opacity-10">
          <svg viewBox="0 0 400 200" className="w-full h-full">
            <circle cx="80" cy="40" r="50" fill="white" opacity="0.8"/>
            <circle cx="320" cy="160" r="70" fill="white" opacity="0.6"/>
            <path d="M 0 120 Q 100 80 200 120 T 400 120" stroke="white" strokeWidth="3" fill="none" opacity="0.7"/>
            <path d="M 0 140 Q 100 100 200 140 T 400 140" stroke="white" strokeWidth="2" fill="none" opacity="0.5"/>
          </svg>
        </div>
        <div className="relative z-10 flex items-start justify-between flex-wrap gap-6">
          <div>
            <div className="inline-block px-3 py-1 bg-white/20 backdrop-blur rounded-full text-xs font-semibold uppercase tracking-wider mb-2">
              📊 Admin Console
            </div>
            <h1 className="text-5xl font-bold mt-3 leading-tight">Program Control Center</h1>
            <p className="text-base opacity-95 mt-3 max-w-2xl leading-relaxed">
              Unified oversight of all batches, districts, and intern cohorts. Track performance metrics, placement readiness, and skill distribution across Andhra Pradesh internship programs.
            </p>
          </div>
          <div className="flex flex-col gap-2">
            <Link to="/batches" className="bg-white/20 hover:bg-white/30 text-white text-sm font-semibold px-5 py-2.5 rounded-xl backdrop-blur transition inline-flex items-center gap-2 whitespace-nowrap">
              <span>✨</span> New Batch
            </Link>
            <Link to="/announcements" className="bg-white text-brand-700 hover:bg-blue-50 text-sm font-semibold px-5 py-2.5 rounded-xl transition inline-flex items-center gap-2 whitespace-nowrap">
              <span>📣</span> Announce
            </Link>
            <Link to="/districts" className="bg-white/20 hover:bg-white/30 text-white text-sm font-semibold px-5 py-2.5 rounded-xl backdrop-blur transition inline-flex items-center gap-2 whitespace-nowrap">
              <span>📍</span> Districts
            </Link>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex items-center justify-between mb-3">
          <h2 className="font-semibold text-slate-800">Filters</h2>
          {(filters.district || filters.batch_id || filters.start_after || filters.start_before) && (
            <button
              onClick={() => setFilters({ district: '', batch_id: '', start_after: '', start_before: '' })}
              className="text-xs text-brand-600 hover:underline">
              Clear all
            </button>
          )}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <div>
            <label className="label">District</label>
            <select className="input" value={filters.district}
                    onChange={(e) => setFilters({ ...filters, district: e.target.value })}>
              <option value="">All districts</option>
              {districts.map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Batch</label>
            <select className="input" value={filters.batch_id}
                    onChange={(e) => setFilters({ ...filters, batch_id: e.target.value })}>
              <option value="">All batches</option>
              {batches.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Start ≥</label>
            <input type="date" className="input" value={filters.start_after}
                   onChange={(e) => setFilters({ ...filters, start_after: e.target.value })} />
          </div>
          <div>
            <label className="label">Start ≤</label>
            <input type="date" className="input" value={filters.start_before}
                   onChange={(e) => setFilters({ ...filters, start_before: e.target.value })} />
          </div>
        </div>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <KpiCard icon="👥" label="Total Interns" value={data.total_interns} accent="from-blue-500 to-blue-700" onClick={() => navigate('/interns')} />
        <KpiCard icon="🎯" label="Technical Leads" value={data.total_tls} accent="from-purple-500 to-purple-700" onClick={() => navigate('/tls')} />
        <KpiCard icon="📚" label="Active Batches" value={data.total_batches} accent="from-emerald-500 to-emerald-700" onClick={() => navigate('/batches')} />
        <KpiCard icon="🏙️" label="Districts" value={Object.keys(data.by_district || {}).length} accent="from-amber-500 to-amber-700" onClick={() => navigate('/districts')} />
      </div>

      {/* Placement readiness with progress bar */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="font-semibold text-slate-800">Placement Readiness</h2>
            <p className="text-xs text-slate-500">Distribution of interns across readiness tiers</p>
          </div>
          <Link to="/placement" className="text-sm text-brand-600 hover:underline">View details →</Link>
        </div>

        {/* Stacked bar */}
        <div className="h-3 rounded-full overflow-hidden bg-slate-100 mb-4 flex">
          <div className="bg-emerald-500" style={{ width: `${((placement.READY||0)/totalPlacement)*100}%` }} title={`Ready: ${placement.READY||0}`}/>
          <div className="bg-amber-400" style={{ width: `${((placement.BORDERLINE||0)/totalPlacement)*100}%` }} title={`Borderline: ${placement.BORDERLINE||0}`}/>
          <div className="bg-rose-400" style={{ width: `${((placement.NOT_READY||0)/totalPlacement)*100}%` }} title={`Not Ready: ${placement.NOT_READY||0}`}/>
        </div>
        <div className="grid grid-cols-3 gap-4">
          <ReadinessCell label="Ready" value={placement.READY || 0} tone="emerald" icon="✓" />
          <ReadinessCell label="Borderline" value={placement.BORDERLINE || 0} tone="amber" icon="!" />
          <ReadinessCell label="Not Ready" value={placement.NOT_READY || 0} tone="rose" icon="✕" />
        </div>
      </div>

      {/* District distribution */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <h2 className="font-semibold text-slate-800">📍 District Distribution</h2>
          <span className="text-xs bg-brand-100 text-brand-700 px-2 py-1 rounded-full font-medium">
            {Object.keys(data.by_district || {}).length} active
          </span>
        </div>
        <div className="space-y-4">
          {Object.entries(data.by_district || {}).map(([d, n]) => (
            <DistrictBar key={d} district={d} count={n} max={data.total_interns || 1} />
          ))}
          {Object.keys(data.by_district || {}).length === 0 && (
            <div className="text-sm text-slate-500 italic">No interns assigned yet.</div>
          )}
        </div>
      </div>

      {/* Batch comparison */}
      <div className="card">
        <h2 className="font-semibold mb-4 text-slate-800">Batch Comparison</h2>
        <div className="overflow-x-auto">
          <table className="table">
            <thead className="bg-slate-50">
              <tr>
                <th className="th">Batch</th>
                <th className="th">District</th>
                <th className="th">Stack</th>
                <th className="th">Start Date</th>
                <th className="th">Week</th>
                <th className="th">Interns</th>
                <th className="th">Avg Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(data.by_batch || []).map((b) => (
                <tr key={b.batch_id} className="hover:bg-slate-50">
                  <td className="td font-medium">{b.name}</td>
                  <td className="td">{b.district}</td>
                  <td className="td"><span className="badge-blue">{b.tech_stack}</span></td>
                  <td className="td text-slate-500">{b.start_date}</td>
                  <td className="td">
                    <WeekProgress current={b.current_week} total={b.duration_weeks || 8} />
                  </td>
                  <td className="td">{b.interns}</td>
                  <td className="td"><ScoreBadge score={b.avg_score} /></td>
                </tr>
              ))}
            </tbody>
          </table>
          {(data.by_batch || []).length === 0 && (
            <div className="text-sm text-slate-500 mt-3 italic">No batches match the current filters.</div>
          )}
        </div>
      </div>
    </div>
  )
}

function KpiCard({ icon, label, value, accent, onClick }) {
  return (
    <div
      onClick={onClick}
      className={`relative overflow-hidden rounded-xl bg-gradient-to-br from-white to-slate-50 shadow-md border border-slate-200 p-5 hover:shadow-xl hover:-translate-y-1 transition ${onClick ? 'cursor-pointer hover:bg-slate-100' : ''}`}
    >
      <div className={`absolute -right-6 -top-6 w-24 h-24 rounded-full bg-gradient-to-br ${accent} opacity-10`} />
      <div className={`absolute -right-10 -bottom-10 w-32 h-32 rounded-full bg-gradient-to-br ${accent} opacity-5`} />
      <div className="relative z-10 flex items-center justify-between">
        <div>
          <div className="text-3xl mb-2">{icon}</div>
          <div className="text-xs uppercase tracking-wide text-slate-500 font-bold">{label}</div>
          <div className="text-4xl font-bold text-slate-900 mt-2">{value}</div>
        </div>
        {onClick && <div className="text-2xl opacity-50">→</div>}
      </div>
    </div>
  )
}

function ReadinessCell({ label, value, tone, icon }) {
  const tones = {
    emerald: 'bg-gradient-to-br from-emerald-50 to-emerald-100 border-emerald-300 text-emerald-800',
    amber:   'bg-gradient-to-br from-amber-50 to-amber-100 border-amber-300 text-amber-800',
    rose:    'bg-gradient-to-br from-rose-50 to-rose-100 border-rose-300 text-rose-800',
  }
  const icons = {
    emerald: 'emerald',
    amber:   'amber',
    rose:    'rose',
  }
  return (
    <div className={`rounded-xl border-2 p-5 shadow-sm hover:shadow-md transition ${tones[tone]}`}>
      <div className="flex items-center justify-between mb-2">
        <div className="text-xs uppercase font-bold tracking-wider">{label}</div>
        <div className="text-2xl">{icon}</div>
      </div>
      <div className="text-4xl font-bold">{value}</div>
    </div>
  )
}

function DistrictBar({ district, count, max }) {
  const pct = Math.round((count / max) * 100)
  return (
    <div>
      <div className="flex justify-between text-sm mb-1.5">
        <span className="font-medium text-slate-700">📍 {district}</span>
        <span className="text-slate-500">{count} interns ({pct}%)</span>
      </div>
      <div className="h-2.5 bg-slate-100 rounded-full overflow-hidden">
        <div className="h-full rounded-full bg-gradient-to-r from-brand-400 to-brand-600 transition-all"
             style={{ width: `${pct}%` }} />
      </div>
    </div>
  )
}

function WeekProgress({ current, total }) {
  const pct = (current / total) * 100
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs font-medium text-slate-600 w-8">{current}/{total}</span>
      <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
        <div className="h-full bg-brand-500 rounded-full" style={{ width: `${pct}%` }} />
      </div>
    </div>
  )
}

function ScoreBadge({ score }) {
  if (score >= 4) return <span className="badge-green">{score}</span>
  if (score >= 3) return <span className="badge-amber">{score}</span>
  if (score > 0)  return <span className="badge-red">{score}</span>
  return <span className="badge-slate">—</span>
}
