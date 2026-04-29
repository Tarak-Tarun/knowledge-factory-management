import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './hooks/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import AppLayout from './layouts/AppLayout'

import LoginPage from './pages/LoginPage'
import SetPasswordPage from './pages/SetPasswordPage'
import ForgotPasswordPage from './pages/ForgotPasswordPage'

// Admin
import AdminDashboard from './pages/admin/AdminDashboard'
import TLManagement from './pages/admin/TLManagement'
import BatchManagement from './pages/admin/BatchManagement'
import BatchDetails from './pages/admin/BatchDetails'
import WeeklyPlans from './pages/admin/WeeklyPlans'
import PlacementReport from './pages/admin/PlacementReport'
import Announcements from './pages/admin/Announcements'
import DistrictMapping from './pages/admin/DistrictMapping'
import DistrictAdmin from './pages/admin/DistrictAdmin'
import AdminInternManagement from './pages/admin/InternManagement'
import InternArchive from './pages/admin/InternArchive'
import LearningTracks from './pages/admin/LearningTracks'
import BatchMapping from './pages/admin/BatchMapping'
import ProgramOverview from './pages/admin/ProgramOverview'
import HiringPartners from './pages/admin/HiringPartners'
import Placements from './pages/admin/Placements'
import AttendanceAdmin from './pages/admin/AttendanceAdmin'

// TL
import TLDashboard from './pages/tl/TLDashboard'
import InternManagement from './pages/tl/InternManagement'
import SubmissionsView from './pages/tl/SubmissionsView'
import EvaluationsPage from './pages/tl/EvaluationsPage'
import AssessmentCriteria from './pages/tl/AssessmentCriteria'

// Intern
import InternDashboard from './pages/intern/InternDashboard'
import MyUpdates from './pages/intern/MyUpdates'
import MyScores from './pages/intern/MyScores'
import MyPlan from './pages/intern/MyPlan'
import MyProjects from './pages/intern/MyProjects'

function HomeRedirect() {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (user.role === 'ADMIN')          return <AdminDashboard />
  if (user.role === 'TECHNICAL_LEAD') return <TLDashboard />
  if (user.role === 'INTERN')         return <InternDashboard />
  return <Navigate to="/login" replace />
}

function AR({ roles, children }) {
  return <ProtectedRoute roles={roles}>{children}</ProtectedRoute>
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public */}
          <Route path="/login"           element={<LoginPage />} />
          <Route path="/set-password"    element={<SetPasswordPage mode="activate" />} />
          <Route path="/reset-password"  element={<SetPasswordPage mode="reset" />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />

          {/* App shell */}
          <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
            <Route index element={<HomeRedirect />} />

            {/* ── Admin ── */}
            <Route path="tls"              element={<AR roles={['ADMIN']}><TLManagement /></AR>} />
            <Route path="batches"          element={<AR roles={['ADMIN']}><BatchManagement /></AR>} />
            <Route path="batches/:batchId" element={<AR roles={['ADMIN']}><BatchDetails /></AR>} />
            <Route path="districts"        element={<AR roles={['ADMIN']}><DistrictAdmin /></AR>} />
            <Route path="plans"            element={<AR roles={['ADMIN']}><WeeklyPlans /></AR>} />
            <Route path="tracks"           element={<AR roles={['ADMIN']}><LearningTracks /></AR>} />
            <Route path="placement"        element={<AR roles={['ADMIN']}><PlacementReport /></AR>} />
            <Route path="announcements"    element={<AR roles={['ADMIN']}><Announcements /></AR>} />
            <Route path="district-mapping" element={<AR roles={['ADMIN']}><DistrictMapping /></AR>} />
            <Route path="batch-mapping"    element={<AR roles={['ADMIN']}><BatchMapping /></AR>} />
            <Route path="program"          element={<AR roles={['ADMIN']}><ProgramOverview /></AR>} />
            <Route path="admin/partners"   element={<AR roles={['ADMIN']}><HiringPartners /></AR>} />
            <Route path="admin/placements" element={<AR roles={['ADMIN']}><Placements /></AR>} />
            <Route path="admin/attendance" element={<AR roles={['ADMIN']}><AttendanceAdmin /></AR>} />
            <Route path="admin/interns"        element={<AR roles={['ADMIN']}><AdminInternManagement /></AR>} />
            <Route path="interns/archive"      element={<AR roles={['ADMIN']}><InternArchive /></AR>} />

            {/* ── Technical Lead ── */}
            <Route path="interns"     element={<AR roles={['TECHNICAL_LEAD']}><InternManagement /></AR>} />
            <Route path="submissions" element={<AR roles={['TECHNICAL_LEAD']}><SubmissionsView /></AR>} />
            <Route path="evaluations" element={<AR roles={['TECHNICAL_LEAD']}><EvaluationsPage /></AR>} />
            <Route path="assessment-criteria" element={<AR roles={['TECHNICAL_LEAD']}><AssessmentCriteria /></AR>} />

            {/* ── Intern ── */}
            <Route path="my-plan"     element={<AR roles={['INTERN']}><MyPlan /></AR>} />
            <Route path="my-projects" element={<AR roles={['INTERN']}><MyProjects /></AR>} />
            <Route path="my-updates"  element={<AR roles={['INTERN']}><MyUpdates /></AR>} />
            <Route path="my-scores"   element={<AR roles={['INTERN']}><MyScores /></AR>} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
