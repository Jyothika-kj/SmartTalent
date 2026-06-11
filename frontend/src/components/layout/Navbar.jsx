import { useAuth } from '../../context/AuthContext'
import { Button } from '../common/Button'
import { useNavigate } from 'react-router-dom'

export const Navbar = () => {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <nav className="bg-white border-b border-border sticky top-0 z-40">
      <div className="px-4 md:px-6 py-4 flex justify-between items-center">
        <div className="hidden md:flex items-center space-x-4">
          <h2 className="text-lg font-heading font-bold text-primary-navy">
            {user?.name || 'User'}
          </h2>
          <p className="text-sm text-gray-600 font-body">{user?.email}</p>
        </div>

        <div className="md:hidden">
          <h1 className="text-lg font-heading font-bold text-primary-navy">TalentEngine</h1>
        </div>

        <Button
          variant="outline"
          size="sm"
          onClick={handleLogout}
          className="flex items-center space-x-2"
        >
          <span className="material-symbols-outlined">logout</span>
          <span className="hidden sm:inline">Logout</span>
        </Button>
      </div>
    </nav>
  )
}
