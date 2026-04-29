import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../lib/api'

export default function InternDashboard() {
  const [data, setData] = useState(null)
  const [profile, setProfile] = useState(null)
  const [announcements, setAnnouncements] = useState([])
  const [checkedIn, setCheckedIn] = useState(false)
  const [criteria, setCriteria] = useState([])
  const [busy, setBusy] = useState(false)
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState(null)

  async function load() {
    setLoading(true)
    setLoadError(null)
    try {
      const [d, p, a, t] = await Promise.all([
        api.get('/dashboard/intern').catch(() => ({ data: null })),
        api.get('/intern/profile'),
        api.get('/announcements').catch(() => ({ data: [] })),
        api.get('/attendance/today').catch(() => ({ data: { checked_in: false } })),
      ])
      setData(d.data)
      setProfile(p.data)
      setAnnouncements(a.data || [])
      setCheckedIn(t.data?.checked_in || false)

      // Load criteria for this intern's stack
      if (p.data?.tech_stack) {
        api.get('/assessment-criteria', { params: { tech_stack: p.data.tech_stack } })
          .then((r) => setCriteria(r.data))
          .catch(() => {})
      }
    } catch (e) {
      console.error('InternDashboard load error:', e)
      setLoadError(e.response?.data?.detail || e.message || 'Failed to load dashboard')
      setProfile(null)
    } finally {
      setLoading(false)
    }
  }
  useEffect(() => { load() }, [])

  async function checkIn() {
    setBusy(true)
    try {
      await api.post('/attendance/check-in')
      setCheckedIn(true)
    } catch (e) {
      alert(e.response?.data?.detail || 'Check-in failed')
    } finally {
      setBusy(false)
    }
  }

  if (loading && !profile) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-slate-600 text-center">
          <div className="text-4xl mb-3">⏳</div>
          <div>Loading your dashboard...</div>
        </div>
      </div>
    )
  }

  if (loadError && !profile) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="card max-w-md border-l-4 border-rose-400 bg-rose-50">
          <div className="text-4xl mb-3 text-center">⚠️</div>
          <div className="font-bold text-rose-900 mb-2">Failed to Load Dashboard</div>
          <div className="text-sm text-rose-700 mb-6">{loadError}</div>
          <button
            onClick={load}
            className="w-full bg-rose-600 hover:bg-rose-700 text-white font-bold py-2 px-4 rounded-lg transition"
          >
            🔄 Retry
          </button>
        </div>
      </div>
    )
  }

  // batch hasn't started yet?
  const today = new Date().toISOString().slice(0, 10)
  const notStarted = profile?.batch_start_date && profile.batch_start_date > today

  return (
    <div className="space-y-6">
      {/* Profile / hero card - Intern themed with TEAL (same as Admin & TL) */}
      <div className="rounded-2xl bg-gradient-to-br from-brand-600 via-brand-700 to-brand-900 text-white p-12 shadow-2xl overflow-hidden relative">
        <div className="absolute inset-0 opacity-10">
          <svg viewBox="0 0 400 200" className="w-full h-full">
            <path d="M 0 100 L 100 50 L 200 100 L 300 30 L 400 80 L 400 200 L 0 200" fill="white"/>
            <circle cx="80" cy="60" r="15" fill="white" opacity="0.8"/>
            <circle cx="200" cy="40" r="20" fill="white" opacity="0.7"/>
            <circle cx="320" cy="50" r="18" fill="white" opacity="0.6"/>
            <path d="M 50 150 Q 150 130 250 150 T 450 150" stroke="white" strokeWidth="2" fill="none" opacity="0.5"/>
          </svg>
        </div>
        <div className="relative z-10 flex items-start justify-between flex-wrap gap-6">
          <div>
            <div className="inline-block px-3 py-1 bg-white/20 backdrop-blur rounded-full text-xs font-semibold uppercase tracking-wider mb-2">
              👋 Welcome Back
            </div>
            <h1 className="text-5xl font-bold mt-3 leading-tight">{profile.name}</h1>
            <div className="flex flex-wrap gap-2 mt-3">
              <span className="bg-white/15 backdrop-blur text-xs px-3 py-1 rounded-full">
                📍 {profile.batch_district || '—'}
              </span>
              <span className="bg-white/15 backdrop-blur text-xs px-3 py-1 rounded-full">
                🎯 {profile.tech_stack || '—'}
              </span>
              <span className="bg-white/15 backdrop-blur text-xs px-3 py-1 rounded-full">
                📚 {profile.batch_name || '—'}
              </span>
              {profile.tl_name && (
                <span className="bg-white/15 backdrop-blur text-xs px-3 py-1 rounded-full">
                  👤 TL: {profile.tl_name}
                </span>
              )}
            </div>
          </div>

          {/* Check-in widget */}
          <div className="bg-white/15 backdrop-blur rounded-2xl p-6 min-w-[260px] border border-white/20">
            <div className="text-xs uppercase font-bold opacity-80 tracking-wider mb-3">📍 Daily Check-in</div>
            {checkedIn ? (
              <div className="flex items-center gap-3 text-emerald-100">
                <div className="text-4xl">✓</div>
                <div>
                  <div className="font-bold text-lg">Checked in</div>
                  <div className="text-xs opacity-75">Good work today!</div>
                </div>
              </div>
            ) : notStarted ? (
              <div className="text-sm opacity-90">
                <div className="font-semibold mb-1">Program Starts</div>
                <div className="text-lg font-bold">{profile.batch_start_date}</div>
                <div className="text-xs opacity-75 mt-2">Get ready for an amazing journey ahead! 🚀</div>
              </div>
            ) : (
              <button onClick={checkIn} disabled={busy}
                      className="w-full bg-white text-brand-700 hover:bg-brand-50 font-bold py-3 px-4 rounded-xl transition disabled:opacity-50 text-lg">
                {busy ? '⏳ Marking…' : '✓ Check In Now'}
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Stats */}
      {data && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <KpiCard icon="📅" label="Current Week" value={`${data.current_week}/8`} accent="from-brand-500 to-brand-700" />
          <KpiCard icon="📈" label="Progress" value={`${data.progress_pct}%`} accent="from-brand-400 to-brand-600" />
          <KpiCard icon="🎯" label="Attendance" value={`${data.attendance_rate}%`} accent="from-brand-500 to-brand-700" />
          <KpiCard icon="⭐" label="Avg Score" value={`${data.avg_score}/5`} accent="from-brand-600 to-brand-800" />
        </div>
      )}

      {/* Assessment Criteria for this intern's stack */}
      {criteria.length > 0 && (
        <div className="card">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold text-slate-800">📐 How you're evaluated — {profile?.tech_stack}</h2>
            <span className="text-xs text-slate-400">Set by your TL</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {criteria.map((c) => {
              const totalMax = criteria.reduce((s, x) => s + x.max_points, 0)
              const pct = totalMax > 0 ? Math.round((c.max_points / totalMax) * 100) : 0
              return (
                <div key={c.id} className="flex items-start gap-3 p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-semibold text-slate-800">{c.name}</div>
                    {c.description && (
                      <div className="text-xs text-slate-500 mt-0.5">{c.description}</div>
                    )}
                  </div>
                  <div className="shrink-0 text-right">
                    <div className="text-sm font-bold text-brand-700">{pct}%</div>
                    <div className="text-xs text-slate-400">{c.max_points} pts</div>
                  </div>
                </div>
              )
            })}
          </div>
          <p className="text-xs text-slate-400 mt-3">
            These criteria are scored each week and contribute to your TL score (out of 4). See full breakdown in My Scores.
          </p>
        </div>
      )}

      {data?.leaves > 2 && (
        <div className="card border-l-4 border-rose-400 bg-rose-50">
          <div className="font-semibold text-rose-800">⚠ {data.leaves} leaves so far</div>
          <div className="text-sm text-rose-700 mt-1">
            More than 2 leaves can affect your evaluation. Check in with your TL.
          </div>
        </div>
      )}

      {/* Announcements */}
      {announcements.length > 0 && (
        <div className="card">
          <h2 className="font-semibold mb-3 text-slate-800">📣 Announcements & Events</h2>
          <ul className="space-y-3">
            {announcements.slice(0, 5).map((a) => (
              <li key={a.id} className="border-l-2 border-brand-300 pl-3">
                <div className="flex items-center gap-2 mb-1">
                  <span className="badge-blue">{a.kind}</span>
                  {a.starts_on && <span className="text-xs text-slate-500">{a.starts_on}</span>}
                </div>
                <div className="font-medium text-slate-900">{a.title}</div>
                <div className="text-sm text-slate-600 mt-1 whitespace-pre-wrap">{a.body}</div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Quick links */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <QuickLink to="/my-plan" icon="📋" title="My Plan" subtitle="This week's tasks & deliverables" />
        <QuickLink to="/my-projects" icon="📂" title="My Projects" subtitle="Submit work proofs & uploads" />
        <QuickLink to="/my-updates" icon="✏️" title="Daily Updates" subtitle="Submit your daily progress" />
      </div>

      {/* Recent feedback */}
      {data?.recent_feedback?.filter((f) => f.feedback)?.length > 0 && (
        <div className="card">
          <h2 className="font-semibold mb-3 text-slate-800">Recent Feedback</h2>
          <ul className="space-y-3">
            {data.recent_feedback.filter((f) => f.feedback).map((f) => (
              <li key={f.week} className="border-l-2 border-amber-400 pl-3 bg-amber-50 rounded-r py-2 pr-2">
                <div className="text-xs font-semibold text-amber-600 uppercase tracking-wide mb-1">Week {f.week}</div>
                <div className="text-sm text-slate-700">{f.feedback}</div>
              </li>
            ))}
          </ul>
        </div>
      )}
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

function QuickLink({ to, icon, title, subtitle }) {
  return (
    <Link to={to} className="relative overflow-hidden rounded-xl bg-gradient-to-br from-white to-slate-50 shadow-md border border-slate-200 p-6 hover:shadow-xl hover:-translate-y-1 transition group">
      <div className={`absolute -right-8 -top-8 w-24 h-24 rounded-full bg-gradient-to-br from-brand-400 to-brand-600 opacity-10 group-hover:opacity-15 transition`} />
      <div className="relative z-10">
        <div className="text-5xl mb-3 group-hover:scale-110 transition">{icon}</div>
        <div className="font-bold text-slate-900 text-lg group-hover:text-brand-700 transition">{title}</div>
        <div className="text-sm text-slate-600 mt-2 group-hover:text-slate-700">{subtitle}</div>
      </div>
    </Link>
  )
}
