import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/AuthContext'

const NAV = {
  ADMIN: [
    { to: '/',                label: '🏠 Dashboard' },
    { to: '/program',         label: '🌊 Program Overview' },
    { to: '/districts',       label: '📍 Districts' },
    { to: '/batches',         label: '📚 Batches' },
    { to: '/tls',             label: '👤 Technical Leads' },
    { to: '/admin/interns',   label: '👥 Interns' },
    { to: '/interns/archive', label: '🗄️ Archive' },
    { to: '/tracks',          label: '📚 Learning Tracks' },
    { to: '/plans',           label: '📋 Weekly Plans' },
    { to: '/district-mapping',label: '🗺 District Mapping' },
    { to: '/batch-mapping',   label: '📚 Batch Mapping' },
    { to: '/announcements',   label: '📣 Announcements' },
    { to: '/admin/partners',  label: '🤝 Hiring Partners' },
    { to: '/admin/placements',label: '🎯 Placements' },
    { to: '/admin/attendance',label: '📅 Attendance' },
    { to: '/placement',       label: '🎓 Placement Report' },
  ],
  TECHNICAL_LEAD: [
    { to: '/',                     label: '🏠 Dashboard' },
    { to: '/interns',              label: '👥 Interns' },
    { to: '/submissions',          label: '✏️ Daily Updates' },
    { to: '/assessment-criteria',  label: '📐 Assessment Criteria' },
    { to: '/evaluations',          label: '⭐ Evaluations' },
  ],
  INTERN: [
    { to: '/',            label: '🏠 Dashboard' },
    { to: '/my-plan',     label: '📋 My Plan' },
    { to: '/my-projects', label: '📂 My Projects' },
    { to: '/my-updates',  label: '✏️ Daily Updates' },
    { to: '/my-scores',   label: '⭐ My Scores' },
  ],
}

const ROLE_STYLE = {
  ADMIN:          {
    badge: 'bg-brand-500/20 text-brand-100',
    label: 'Administrator',
    hero: 'from-brand-700 to-brand-900',
    accent: 'text-brand-300',
  },
  TECHNICAL_LEAD: {
    badge: 'bg-brand-500/20 text-brand-100',
    label: 'Technical Lead',
    hero: 'from-brand-700 to-brand-900',
    accent: 'text-brand-300',
  },
  INTERN:         {
    badge: 'bg-brand-500/20 text-brand-100',
    label: 'Intern',
    hero: 'from-brand-700 to-brand-900',
    accent: 'text-brand-300',
  },
}

export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const items = NAV[user?.role] || []
  const style = ROLE_STYLE[user?.role] || ROLE_STYLE.INTERN

  function handleLogout() {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className={`w-64 bg-gradient-to-b ${style.hero} text-slate-100 flex flex-col shadow-2xl relative overflow-hidden`}>

        {/* ── Neural network background ── */}
        <svg className="absolute inset-0 w-full h-full pointer-events-none" viewBox="0 0 256 700" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
          {/* === connections layer 1→2 === */}
          {[[30,120],[30,210],[30,300],[30,390]].map(([y1],i) =>
            [[80,80],[80,170],[80,260],[80,350],[80,440]].map(([x2,y2],j) => (
              <line key={`a${i}${j}`} x1="30" y1={y1} x2={x2} y2={y2} stroke="white" strokeWidth="0.5" opacity="0.08"/>
            ))
          )}
          {/* === connections layer 2→3 === */}
          {[[80,80],[80,170],[80,260],[80,350],[80,440]].map(([x1,y1],i) =>
            [[150,140],[150,250],[150,360],[150,470]].map(([x2,y2],j) => (
              <line key={`b${i}${j}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke="white" strokeWidth="0.5" opacity="0.08"/>
            ))
          )}
          {/* === connections layer 3→4 === */}
          {[[150,140],[150,250],[150,360],[150,470]].map(([x1,y1],i) =>
            [[220,200],[220,340],[220,480]].map(([x2,y2],j) => (
              <line key={`c${i}${j}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke="white" strokeWidth="0.5" opacity="0.08"/>
            ))
          )}

          {/* === animated signal flows === */}
          <line className="signal"   x1="30" y1="210" x2="80"  y2="170" stroke="cyan"  strokeWidth="1.5" opacity="0.5"/>
          <line className="signal-2" x1="80" y1="260" x2="150" y2="250" stroke="cyan"  strokeWidth="1.5" opacity="0.5"/>
          <line className="signal-3" x1="150" y1="360" x2="220" y2="340" stroke="cyan" strokeWidth="1.5" opacity="0.5"/>
          <line className="signal"   x1="30" y1="390" x2="80"  y2="350" stroke="violet" strokeWidth="1.5" opacity="0.4"/>
          <line className="signal-2" x1="80" y1="440" x2="150" y2="470" stroke="violet" strokeWidth="1.5" opacity="0.4"/>

          {/* === layer 1 nodes === */}
          {[120,210,300,390].map((y,i) => (
            <circle key={`n1${i}`} className={i%3===0?'node-pulse':i%3===1?'node-pulse-2':'node-pulse-3'} cx="30" cy={y} r="4" fill="white" opacity="0.3"/>
          ))}
          {/* === layer 2 nodes === */}
          {[80,170,260,350,440].map((y,i) => (
            <circle key={`n2${i}`} className={i%3===0?'node-pulse-2':i%3===1?'node-pulse-3':'node-pulse'} cx="80" cy={y} r="3.5" fill="cyan" opacity="0.35"/>
          ))}
          {/* === layer 3 nodes === */}
          {[140,250,360,470].map((y,i) => (
            <circle key={`n3${i}`} className={i%3===0?'node-pulse':i%3===1?'node-pulse-2':'node-pulse-3'} cx="150" cy={y} r="3.5" fill="white" opacity="0.3"/>
          ))}
          {/* === layer 4 nodes === */}
          {[200,340,480].map((y,i) => (
            <circle key={`n4${i}`} className={i%2===0?'node-pulse-3':'node-pulse'} cx="220" cy={y} r="4" fill="violet" opacity="0.35"/>
          ))}

          {/* === small circuit traces at bottom === */}
          <path d="M 10 580 h 20 v -15 h 30 v 15 h 20" stroke="white" strokeWidth="0.5" opacity="0.12" fill="none"/>
          <path d="M 100 600 h 25 v -20 h 40 v 10 h 20" stroke="cyan" strokeWidth="0.5" opacity="0.1" fill="none"/>
          <path d="M 170 570 h 15 v 20 h 50 v -15 h 10" stroke="white" strokeWidth="0.5" opacity="0.12" fill="none"/>
          <circle cx="30" cy="580" r="2" fill="white" opacity="0.2"/>
          <circle cx="100" cy="600" r="2" fill="cyan" opacity="0.2"/>
          <circle cx="236" cy="575" r="2" fill="white" opacity="0.2"/>
        </svg>

        {/* Logo & Header - CoastalSeven Branding */}
        <div className="px-6 py-6 border-b border-white/20 bg-black/20 relative z-10">
          <Link to="/" className="block">
            {/* CoastalSeven Logo Placeholder */}
            <div className="flex items-center gap-2 mb-3">
              <div className="w-10 h-10 rounded-full bg-white/30 flex items-center justify-center font-bold text-lg">
                🌊
              </div>
              <div className="text-lg font-black tracking-tighter">COASTAL</div>
            </div>
            <div className="text-sm font-bold leading-tight text-white/90">Knowledge Factory</div>
            <div className={`text-xs mt-2 ${style.accent} font-semibold uppercase tracking-widest`}>{style.label}</div>
          </Link>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-4 py-6 space-y-1 overflow-y-auto relative z-10">
          <div className="text-xs uppercase font-bold tracking-wider text-white/50 px-3 mb-3">Navigation</div>
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                `flex items-center px-4 py-2.5 rounded-lg text-sm font-medium transition ${
                  isActive
                    ? 'bg-white/25 text-white shadow-lg backdrop-blur'
                    : 'text-slate-200 hover:bg-white/15 hover:text-white'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        {/* User footer */}
        <div className="px-4 py-5 border-t border-white/20 space-y-4 bg-black/10 relative z-10">
          <div className="flex items-center gap-3">
            <div className={`w-10 h-10 rounded-full ${style.accent} flex items-center justify-center font-bold text-lg bg-white/20 backdrop-blur`}>
              {user?.name?.charAt(0).toUpperCase()}
            </div>
            <div className="overflow-hidden flex-1">
              <div className="text-sm font-semibold truncate">{user?.name}</div>
              <div className="text-xs text-slate-300 truncate">{user?.email}</div>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full text-left text-sm text-slate-200 hover:text-white font-medium px-3 py-2 rounded-lg hover:bg-white/10 transition"
          >
            👋 Sign Out
          </button>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 overflow-auto relative"
            style={{
              backgroundColor: '#f8fafc',
              backgroundImage: `
                radial-gradient(circle, #c7d2fe 1px, transparent 1px),
                linear-gradient(to right, #e0e7ff 1px, transparent 1px),
                linear-gradient(to bottom, #e0e7ff 1px, transparent 1px)
              `,
              backgroundSize: '28px 28px, 56px 56px, 56px 56px',
            }}>
        {/* Floating AI / robotics accent — top-right corner */}
        <svg className="absolute top-6 right-8 opacity-[0.06] pointer-events-none select-none" width="260" height="260" viewBox="0 0 260 260" aria-hidden="true">
          {/* Robot head outline */}
          <rect x="70" y="60" width="120" height="90" rx="12" stroke="#6366f1" strokeWidth="3" fill="none"/>
          {/* Eyes */}
          <circle cx="105" cy="95" r="12" stroke="#6366f1" strokeWidth="2.5" fill="none"/>
          <circle cx="155" cy="95" r="12" stroke="#6366f1" strokeWidth="2.5" fill="none"/>
          <circle cx="105" cy="95" r="4" fill="#6366f1"/>
          <circle cx="155" cy="95" r="4" fill="#6366f1"/>
          {/* Mouth */}
          <rect x="98" y="118" width="64" height="8" rx="4" fill="#6366f1" opacity="0.6"/>
          {/* Antenna */}
          <line x1="130" y1="60" x2="130" y2="35" stroke="#6366f1" strokeWidth="2.5"/>
          <circle cx="130" cy="30" r="6" stroke="#6366f1" strokeWidth="2.5" fill="none"/>
          {/* Neck */}
          <rect x="118" y="150" width="24" height="14" rx="4" fill="none" stroke="#6366f1" strokeWidth="2"/>
          {/* Body */}
          <rect x="60" y="164" width="140" height="70" rx="10" stroke="#6366f1" strokeWidth="2.5" fill="none"/>
          {/* Body detail lines */}
          <line x1="100" y1="175" x2="100" y2="225" stroke="#6366f1" strokeWidth="1.5" opacity="0.5"/>
          <line x1="160" y1="175" x2="160" y2="225" stroke="#6366f1" strokeWidth="1.5" opacity="0.5"/>
          <circle cx="130" cy="200" r="10" stroke="#6366f1" strokeWidth="2" fill="none"/>
          {/* Arms */}
          <rect x="18" y="168" width="42" height="22" rx="8" stroke="#6366f1" strokeWidth="2" fill="none"/>
          <rect x="200" y="168" width="42" height="22" rx="8" stroke="#6366f1" strokeWidth="2" fill="none"/>
          {/* Orbit ring */}
          <ellipse cx="130" cy="130" rx="100" ry="35" stroke="#818cf8" strokeWidth="1" fill="none" opacity="0.5" strokeDasharray="6 4"/>
          {/* Neural dots around */}
          <circle cx="30"  cy="60"  r="3" fill="#6366f1"/>
          <circle cx="230" cy="60"  r="3" fill="#6366f1"/>
          <circle cx="20"  cy="200" r="3" fill="#6366f1"/>
          <circle cx="240" cy="200" r="3" fill="#6366f1"/>
          <line x1="30"  y1="60"  x2="70"  y2="85"  stroke="#6366f1" strokeWidth="0.8" opacity="0.5"/>
          <line x1="230" y1="60"  x2="190" y2="85"  stroke="#6366f1" strokeWidth="0.8" opacity="0.5"/>
          <line x1="20"  y1="200" x2="60"  y2="190" stroke="#6366f1" strokeWidth="0.8" opacity="0.5"/>
          <line x1="240" y1="200" x2="200" y2="190" stroke="#6366f1" strokeWidth="0.8" opacity="0.5"/>
        </svg>

        <div className="max-w-7xl mx-auto p-6 relative z-10">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
