import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { ProtectedRoute } from './components/layout/ProtectedRoute'

// Auth Pages
import { Login } from './pages/auth/Login'
import { Register } from './pages/auth/Register'

// Recruiter Pages
import { RecruiterDashboard } from './pages/recruiter/RecruiterDashboard'
import { JobRoles } from './pages/recruiter/JobRoles'
import { ResumeUpload } from './pages/recruiter/ResumeUpload'
import { Candidates } from './pages/recruiter/Candidates'
import { Ranking } from './pages/recruiter/Ranking'
import { Shortlisted } from './pages/recruiter/Shortlisted'

// Admin Pages
import { AdminDashboard } from './pages/admin/AdminDashboard'
import { Recruiters } from './pages/admin/Recruiters'
import { AdminJobs } from './pages/admin/AdminJobs'
import { AdminCandidates } from './pages/admin/AdminCandidates'
import { AdminResumeUploads } from './pages/admin/AdminResumeUploads'
import { AdminRankings } from './pages/admin/AdminRankings'

function App() {
  return (
    <Router>
      <AuthProvider>
        <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Recruiter Routes */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute requiredRole="recruiter">
                <RecruiterDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/jobs"
            element={
              <ProtectedRoute requiredRole="recruiter">
                <JobRoles />
              </ProtectedRoute>
            }
          />
          <Route
            path="/upload"
            element={
              <ProtectedRoute requiredRole="recruiter">
                <ResumeUpload />
              </ProtectedRoute>
            }
          />
          <Route
            path="/candidates"
            element={
              <ProtectedRoute requiredRole="recruiter">
                <Candidates />
              </ProtectedRoute>
            }
          />
          <Route
            path="/ranking"
            element={
              <ProtectedRoute requiredRole="recruiter">
                <Ranking />
              </ProtectedRoute>
            }
          />
          <Route
            path="/shortlisted"
            element={
              <ProtectedRoute requiredRole="recruiter">
                <Shortlisted />
              </ProtectedRoute>
            }
          />

          {/* Admin Routes */}
          <Route
            path="/admin/dashboard"
            element={
              <ProtectedRoute requiredRole="admin">
                <AdminDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/recruiters"
            element={
              <ProtectedRoute requiredRole="admin">
                <Recruiters />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/jobs"
            element={
              <ProtectedRoute requiredRole="admin">
                <AdminJobs />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/candidates"
            element={
              <ProtectedRoute requiredRole="admin">
                <AdminCandidates />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/resume-uploads"
            element={
              <ProtectedRoute requiredRole="admin">
                <AdminResumeUploads />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/rankings"
            element={
              <ProtectedRoute requiredRole="admin">
                <AdminRankings />
              </ProtectedRoute>
            }
          />

          {/* Default Route */}
          <Route path="/" element={<Navigate to="/login" />} />
          <Route path="*" element={<Navigate to="/login" />} />
        </Routes>
      </AuthProvider>
    </Router>
  )
}

export default App
