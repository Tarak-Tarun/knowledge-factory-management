import { useEffect, useMemo, useState } from 'react'
import api from '../../lib/api'

function fmtISO(d) { return d.toISOString().slice(0, 10) }

function buildRange(start, end) {
  const out = []
  const cur = new Date(start)
  const stop = new Date(end)
  while (cur <= stop) {
    out.push(fmtISO(cur))
    cur.setDate(cur.getDate() + 1)
  }
  return out
}

export default function AttendanceAdmin() {
  const today = new Date()
  const defaultStart = new Date()
  defaultStart.setDate(today.getDate() - 13)  // last 14 days

  const [interns, setInterns] = useState([])
  const [internId, setInternId] = useState('')
  const [start, setStart] = useState(fmtISO(defaultStart))
  const [end, setEnd] = useState(fmtISO(today))
  const [records, setRecords] = useState([])
  const [err, setErr] = useState('')
  const [loading, setLoading] = useState(false)
  const [search, setSearch] = useState('')

  async function loadInterns() {
    try {
      const r = await api.get('/users?role=INTERN')
      setInterns(r.data)
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed to load interns')
    }
  }
  useEffect(() => { loadInterns() }, [])

  async function loadAttendance() {
    if (!internId) { setRecords([]); return }
    setLoading(true)
    try {
      const r = await api.get('/attendance', { params: { user_id: internId, start, end } })
      setRecords(r.data); setErr('')
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed to load attendance')
    } finally {
      setLoading(false)
    }
  }
  useEffect(() => { loadAttendance() }, [internId, start, end])

  async function setStatus(day, status) {
    try {
      await api.post('/attendance/mark', { user_id: internId, day, status })
      loadAttendance()
    } catch (e) {
      alert(e.response?.data?.detail || 'Update failed')
    }
  }

  async function clearDay(day) {
    const rec = records.find(r => r.day === day)
    if (!rec) return
    if (!confirm(`Clear attendance entry for ${day}? (counts as Leave)`)) return
    try {
      await api.delete(`/attendance/${rec.id}`)
      loadAttendance()
    } catch (e) {
      alert(e.response?.data?.detail || 'Delete failed')
    }
  }

  // Build a calendar of every weekday in the chosen window with current state
  const calendar = useMemo(() => {
    if (!internId) return []
    const byDay = Object.fromEntries(records.map(r => [r.day, r]))
    return buildRange(start, end).map(d => {
      const dt = new Date(d)
      const weekday = dt.getDay()           // 0 Sun .. 6 Sat
      const isWorkday = weekday >= 1 && weekday <= 6   // Mon..Sat
      const rec = byDay[d]
      let label = 'Unmarked'
      let tone = 'bg-slate-100 text-slate-500'
      if (rec?.status === 'PRESENT') { label = 'Present'; tone = 'bg-emerald-100 text-emerald-700' }
      else if (rec?.status === 'LEAVE') { label = 'Leave'; tone = 'bg-amber-100 text-amber-700' }
      else if (!rec && isWorkday && d <= fmtISO(today)) { label = 'Leave (no record)'; tone = 'bg-rose-50 text-rose-600' }
      else if (!isWorkday) { label = 'Sunday'; tone = 'bg-slate-200 text-slate-400' }
      return { day: d, weekday, isWorkday, rec, label, tone }
    }).reverse()
  }, [records, internId, start, end])

  const filteredInterns = interns.filter(i => {
    if (!search) return true
    const q = search.toLowerCase()
    return `${i.name} ${i.email}`.toLowerCase().includes(q)
  })

  const presentCount = records.filter(r => r.status === 'PRESENT').length
  const leaveCount = records.filter(r => r.status === 'LEAVE').length

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-black text-brand-900">📅 Attendance Override</h1>
        <p className="text-sm text-slate-600 mt-1">
          Pick an intern, then mark, change, or clear their attendance for any date.
        </p>
      </div>

      <div className="bg-white rounded-xl shadow p-4 grid grid-cols-1 md:grid-cols-4 gap-3 items-end">
        <div className="md:col-span-2">
          <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">Intern</label>
          <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search by name or email…"
                 className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm mb-2" />
          <select value={internId} onChange={e => setInternId(e.target.value)}
                  className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm">
            <option value="">Select intern…</option>
            {filteredInterns.map(i => <option key={i.id} value={i.id}>{i.name} · {i.email}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">From</label>
          <input type="date" value={start} onChange={e => setStart(e.target.value)}
                 className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm" />
        </div>
        <div>
          <label className="block text-xs font-semibold uppercase text-slate-600 mb-1">To</label>
          <input type="date" value={end} onChange={e => setEnd(e.target.value)}
                 className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm" />
        </div>
      </div>

      {err && <div className="bg-red-50 border border-red-200 text-red-700 text-sm p-3 rounded-lg">{err}</div>}

      {!internId ? (
        <div className="bg-white rounded-xl shadow p-8 text-center text-slate-500">
          Select an intern to view and edit attendance.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-3 gap-3">
            <Stat label="Present (window)" value={presentCount} accent="emerald" />
            <Stat label="Leave (window)" value={leaveCount} accent="amber" />
            <Stat label="Days shown" value={calendar.length} />
          </div>

          {loading ? (
            <div className="bg-white rounded-xl shadow p-8 text-center text-slate-500">Loading…</div>
          ) : (
            <div className="bg-white rounded-xl shadow overflow-hidden">
              <table className="w-full text-sm">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3 text-left font-semibold text-slate-700">Date</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-700">Day</th>
                    <th className="px-4 py-3 text-left font-semibold text-slate-700">Current</th>
                    <th className="px-4 py-3 text-right font-semibold text-slate-700">Mark as</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {calendar.map(c => {
                    const dayName = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][c.weekday]
                    return (
                      <tr key={c.day} className={`${c.isWorkday ? '' : 'opacity-60'} hover:bg-slate-50`}>
                        <td className="px-4 py-2.5 font-medium text-slate-800">{c.day}</td>
                        <td className="px-4 py-2.5 text-slate-600">{dayName}</td>
                        <td className="px-4 py-2.5">
                          <span className={`text-xs font-bold uppercase tracking-wider px-2 py-1 rounded ${c.tone}`}>{c.label}</span>
                        </td>
                        <td className="px-4 py-2.5 text-right space-x-1">
                          <button onClick={() => setStatus(c.day, 'PRESENT')}
                                  className="text-xs font-semibold px-2.5 py-1 rounded bg-emerald-50 text-emerald-700 hover:bg-emerald-100">✅ Present</button>
                          <button onClick={() => setStatus(c.day, 'LEAVE')}
                                  className="text-xs font-semibold px-2.5 py-1 rounded bg-amber-50 text-amber-700 hover:bg-amber-100">🌴 Leave</button>
                          {c.rec && (
                            <button onClick={() => clearDay(c.day)}
                                    className="text-xs font-semibold px-2.5 py-1 rounded bg-slate-100 text-slate-600 hover:bg-slate-200">🗑 Clear</button>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  )
}

function Stat({ label, value, accent }) {
  const tone = {
    emerald: 'text-emerald-700',
    amber: 'text-amber-700',
  }[accent] || 'text-brand-700'
  return (
    <div className="bg-white rounded-xl shadow p-4">
      <div className="text-[11px] uppercase tracking-wider font-semibold text-slate-500">{label}</div>
      <div className={`text-2xl font-black mt-1 ${tone}`}>{value}</div>
    </div>
  )
}
