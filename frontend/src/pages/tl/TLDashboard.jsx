import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../../lib/api'

export default function TLDashboard() {
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [selectedBatch, setSelectedBatch] = useState('')

  useEffect(() => {
    api.get('/dashboard/tl').then((r) => setData(r.data))
  }, [])

  if (!data) return <div className="text-slate-500">Loading…</div>

  const batches = data.batches || []

  return (
    <div className="space-y-6">
      {/* Hero - Technical Lead dashboard with TEAL theme */}
      <div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white p-12 shadow-2xl overflow-hidden relative">
        <div className="absolute inset-0 opacity-10">
          <svg viewBox="0 0 400 200" className="w-full h-full">
            <rect x="20" y="40" width="60" height="100" fill="white" rx="5" opacity="0.8"/>
            <rect x="100" y="30" width="60" height="110" fill="white" rx="5" opacity="0.7"/>
            <rect x="180" y="50" width="60" height="90" fill="white" rx="5" opacity="0.7"/>
            <rect x="260" y="35" width="60" height="105" fill="white" rx="5" opacity="0.6"/>
            <rect x="340" y="60" width="60" height="80" fill="white" rx="5" opacity="0.6"/>
            <line x1="0" y1="140" x2="400" y2="140" stroke="white" strokeWidth="3" opacity="0.5"/>
          </svg>
        </div>
        <div className="relative z-10">
          <div className="inline-block px-3 py-1 bg-white/20 backdrop-blur rounded-full text-xs font-semibold uppercase tracking-wider mb-2">
            🎯 Technical Lead Console
          </div>
          <h1 className="text-5xl font-bold mt-3 leading-tight">Team Performance Hub</h1>
          <p className="text-base opacity-95 mt-3 max-w-2xl leading-relaxed">
            Real-time oversight of your interns across all batches. Monitor progress, identify risks, and nurture talent with data-driven insights.
          </p>
        </div>
      </div>

      {/* Batch summary cards (with timeframe info) - TEAL THEME */}
      {batches.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {batches.map((b) => (
            <div key={b.id}
                 className={`relative overflow-hidden rounded-xl bg-gradient-to-br from-white to-slate-50 shadow-md border transition cursor-pointer ${selectedBatch === b.id ? 'ring-2 ring-brand-500 border-brand-300 shadow-brand-200' : 'border-slate-200 hover:shadow-lg hover:-translate-y-1'}`}
                 onClick={() => navigate(`/batches/${b.id}`)}>
              <div className={`absolute -right-6 -top-6 w-24 h-24 rounded-full bg-gradient-to-br from-brand-400 to-brand-600 opacity-10 transition`} />
              <div className="relative z-10 p-5">
                <div className="flex items-start justify-between mb-3">
                  <div>
                    <div className="font-bold text-slate-900 text-lg">{b.name}</div>
                    <div className="text-xs text-slate-600 mt-1">📍 {b.district} • {b.tech_stack}</div>
                  </div>
                  <span className="inline-flex items-center gap-1 bg-emerald-100 text-emerald-800 text-xs font-bold px-2 py-1 rounded-full">
                    W{b.current_week}/{b.duration_weeks}
                  </span>
                </div>
                <div className="text-xs text-slate-500 mb-3">
                  📅 Started {b.start_date}
                </div>
                <div className="space-y-2">
                  <div className="h-2 bg-slate-200 rounded-full overflow-hidden">
                    <div className="h-full bg-gradient-to-r from-emerald-400 to-emerald-600 rounded-full transition-all"
                         style={{ width: `${(b.current_week / b.duration_weeks) * 100}%` }} />
                  </div>
                  <div className="text-xs text-slate-500 text-right font-medium">
                    {Math.round((b.current_week / b.duration_weeks) * 100)}% complete
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* KPIs - TEAL THEME */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <KpiCard icon="👥" label="Total Interns" value={data.intern_count} accent="from-brand-500 to-brand-700" />
        <KpiCard icon="✅" label="Active" value={data.active_count} accent="from-brand-600 to-brand-800" />
        <KpiCard icon="⏸" label="Inactive" value={data.inactive_count} accent="from-amber-500 to-amber-700" />
        <KpiCard icon="📅" label="Current Week" value={`${data.current_week}/8`} accent="from-brand-500 to-brand-700" />
      </div>

      {/* Performance breakdown — with names */}
      <div className="card">
        <h2 className="font-semibold mb-4 text-slate-800">Performance Breakdown</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <PerfPanel title="Top performers" subtitle="Score ≥ 4" tone="emerald"
                     items={data.top_performers_list || []} />
          <PerfPanel title="Average" subtitle="Score 3 – 3.9" tone="amber"
                     items={data.average_performers_list || []} />
          <PerfPanel title="Low performers" subtitle="Score < 3" tone="rose"
                     items={data.low_performers_list || []} />
        </div>
      </div>

      {/* Risk flags */}
      <div className="card">
        <div className="flex justify-between items-center mb-3">
          <h2 className="font-semibold text-slate-800">Risk Flags</h2>
          <span className="text-xs text-slate-500">{data.risk_flags?.length || 0} interns flagged</span>
        </div>
        {(!data.risk_flags || data.risk_flags.length === 0) ? (
          <div className="text-sm text-slate-500 italic">No flags — everyone is on track.</div>
        ) : (
          <ul className="space-y-2">
            {data.risk_flags.map((r) => (
              <li key={r.intern_id} className="flex justify-between items-center p-3 bg-rose-50 border border-rose-100 rounded-lg">
                <span className="font-medium text-slate-800">⚠ {r.name}</span>
                <div className="flex gap-1 flex-wrap justify-end">
                  {r.flags.map((f) => <span key={f} className="badge-red">{f}</span>)}
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}

function KpiCard({ icon, label, value, accent }) {
  return (
    <div className="relative overflow-hidden rounded-xl bg-gradient-to-br from-white to-slate-50 shadow-md border border-slate-200 p-5 hover:shadow-lg hover:-translate-y-1 transition">
      <div className={`absolute -right-6 -top-6 w-24 h-24 rounded-full bg-gradient-to-br ${accent} opacity-10`} />
      <div className={`absolute -right-10 -bottom-10 w-32 h-32 rounded-full bg-gradient-to-br ${accent} opacity-5`} />
      <div className="relative z-10">
        <div className="text-3xl mb-2">{icon}</div>
        <div className="text-xs uppercase tracking-wide text-slate-500 font-bold">{label}</div>
        <div className="text-4xl font-bold text-slate-900 mt-2">{value}</div>
      </div>
    </div>
  )
}

function PerfPanel({ title, subtitle, tone, items }) {
  const tones = {
    emerald: { bg: 'from-emerald-50 to-emerald-100', border: 'emerald-300', header: 'emerald-700', item: 'emerald-100' },
    amber:   { bg: 'from-amber-50 to-amber-100', border: 'amber-300', header: 'amber-700', item: 'amber-100' },
    rose:    { bg: 'from-rose-50 to-rose-100', border: 'rose-300', header: 'rose-700', item: 'rose-100' },
  }
  const t = tones[tone]
  return (
    <div className={`relative overflow-hidden rounded-xl bg-gradient-to-br ${t.bg} border-2 border-${t.border} p-5 shadow-sm`}>
      <div className={`absolute -right-8 -top-8 w-20 h-20 rounded-full bg-current opacity-10`} style={{ color: `rgb(${tone === 'emerald' ? '5, 150, 105' : tone === 'amber' ? '217, 119, 6' : '244, 63, 94'})` }} />
      <div className="relative z-10">
        <div className="flex justify-between items-start mb-4">
          <div>
            <div className={`font-bold text-lg text-${t.header}`}>{title}</div>
            <div className={`text-xs text-${t.header} opacity-75 mt-1`}>{subtitle}</div>
          </div>
          <div className={`text-3xl font-bold text-${t.header}`}>{items.length}</div>
        </div>
        {items.length === 0 ? (
          <div className="text-xs text-slate-500 italic mt-3">No interns in this category yet.</div>
        ) : (
          <ul className="text-sm space-y-2 mt-3">
            {items.slice(0, 8).map((p) => (
              <li key={p.id} className={`flex justify-between items-center bg-white rounded-lg px-3 py-2 shadow-sm hover:shadow-md transition`}>
                <span className="font-semibold text-slate-700 truncate">{p.name}</span>
                <span className={`text-xs font-bold px-2 py-1 rounded bg-${t.item} text-${t.header}`}>{p.score}/5</span>
              </li>
            ))}
            {items.length > 8 && (
              <li className="text-xs text-slate-600 italic font-medium px-3 py-2">+ {items.length - 8} more interns</li>
            )}
          </ul>
        )}
      </div>
    </div>
  )
}
