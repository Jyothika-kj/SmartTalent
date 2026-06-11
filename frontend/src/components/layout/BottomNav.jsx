import { NavLink, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

export const BottomNav = () => {
  const { user } = useAuth()
  const location = useLocation()

  const isRecruiter = user?.role === 'recruiter'

  const recruiterLinks = [
    { path: '/dashboard', label: 'Overview', icon: 'dashboard' },
    { path: '/jobs', label: 'Roles', icon: 'work' },
    { path: '/upload', label: 'Parser', icon: 'upload_file' },
    { path: '/candidates', label: 'Talent', icon: 'groups' },
    { path: '/ranking', label: 'Ranking', icon: 'leaderboard' },
  ]

  const adminLinks = [
    { path: '/admin/dashboard', label: 'Overview', icon: 'dashboard' },
    { path: '/admin/recruiters', label: 'Recruiters', icon: 'person' },
    { path: '/admin/jobs', label: 'Jobs', icon: 'work' },
    { path: '/admin/candidates', label: 'Candidates', icon: 'groups' },
    { path: '/admin/resume-uploads', label: 'Uploads', icon: 'folder' },
  ]

  const links = isRecruiter ? recruiterLinks : adminLinks

  return (
    <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-border z-40">
      <div className="flex justify-around">
        {links.map((link) => (
          <NavLink
            key={link.path}
            to={link.path}
            className={({ isActive }) =>
              `flex-1 flex flex-col items-center justify-center py-3 transition-colors ${
                isActive ? 'text-secondary-teal bg-secondary-light bg-opacity-10' : 'text-gray-600'
              }`
            }
          >
            <span className="material-symbols-outlined text-xl">{link.icon}</span>
            <span className="text-xs mt-1 font-body">{link.label}</span>
          </NavLink>
        ))}
      </div>
    </nav>
  )
}
