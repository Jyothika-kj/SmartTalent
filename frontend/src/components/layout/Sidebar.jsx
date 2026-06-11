import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

export const Sidebar = () => {
  const { user } = useAuth()
  const location = useLocation()

  const isRecruiter = user?.role === 'recruiter'

  const recruiterLinks = [
    { path: '/dashboard', label: 'Overview', icon: 'dashboard' },
    { path: '/jobs', label: 'Active Roles', icon: 'work' },
    { path: '/upload', label: 'Resume Parser', icon: 'upload_file' },
    { path: '/candidates', label: 'Talent Pool', icon: 'groups' },
    { path: '/ranking', label: 'Ranking', icon: 'leaderboard' },
    { path: '/shortlisted', label: 'Shortlisted', icon: 'star' },
  ]

  const adminLinks = [
    { path: '/admin/dashboard', label: 'Overview', icon: 'dashboard' },
    { path: '/admin/recruiters', label: 'Recruiters', icon: 'person' },
    { path: '/admin/jobs', label: 'Job Roles', icon: 'work' },
    { path: '/admin/candidates', label: 'Candidates', icon: 'groups' },
    { path: '/admin/resume-uploads', label: 'Resume Uploads', icon: 'folder' },
    { path: '/admin/rankings', label: 'Rankings', icon: 'leaderboard' },
  ]

  const links = isRecruiter ? recruiterLinks : adminLinks

  return (
    <aside className="hidden md:block w-64 bg-primary-navy text-white p-6 min-h-screen">
      <div className="mb-12">
        <h1 className="text-2xl font-heading font-bold">TalentEngine</h1>
        <p className="text-gray-400 text-sm font-body">HR-tech Platform</p>
      </div>

      <nav className="space-y-2">
        {links.map((link) => (
          <Link
            key={link.path}
            to={link.path}
            className={`flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
              location.pathname === link.path
                ? 'bg-secondary-teal text-white'
                : 'text-gray-300 hover:bg-primary-dark'
            }`}
          >
            <span className="material-symbols-outlined text-xl">{link.icon}</span>
            <span className="font-body">{link.label}</span>
          </Link>
        ))}
      </nav>
    </aside>
  )
}
