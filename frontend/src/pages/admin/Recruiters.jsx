import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Button } from '../../components/common/Button'
import { Badge } from '../../components/common/Badge'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const Recruiters = () => {
  const [recruiters, setRecruiters] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchRecruiters()
  }, [])

  const fetchRecruiters = async () => {
    try {
      const response = await axiosInstance.get('/admin/recruiters')
      setRecruiters(response.data)
    } catch (err) {
      setError('Failed to load recruiters')
    } finally {
      setLoading(false)
    }
  }

  const handleToggleStatus = async (recruiterId, currentStatus) => {
    try {
      await axiosInstance.put(`/admin/recruiters/${recruiterId}/toggle-status`)
      fetchRecruiters()
    } catch (err) {
      alert('Failed to update recruiter status')
    }
  }

  if (loading) return <Loader fullScreen />

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Recruiters</h1>
          <p className="text-gray-600 font-body">Manage recruiter accounts</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        <div className="card overflow-x-auto">
          <table className="w-full text-sm font-body">
            <thead className="bg-gray-50 border-b border-border">
              <tr>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Name</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Email</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Company</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Status</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody>
              {recruiters.map((recruiter) => (
                <tr key={recruiter.id} className="border-b border-border hover:bg-gray-50">
                  <td className="px-4 py-2">{recruiter.name}</td>
                  <td className="px-4 py-2">{recruiter.email}</td>
                  <td className="px-4 py-2">{recruiter.company || 'N/A'}</td>
                  <td className="px-4 py-2">
                    <Badge variant={recruiter.is_active ? 'success' : 'danger'}>
                      {recruiter.is_active ? 'Active' : 'Inactive'}
                    </Badge>
                  </td>
                  <td className="px-4 py-2">
                    <Button
                      variant={recruiter.is_active ? 'danger' : 'secondary'}
                      size="sm"
                      onClick={() => handleToggleStatus(recruiter.id, recruiter.is_active)}
                    >
                      {recruiter.is_active ? 'Deactivate' : 'Activate'}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </AppLayout>
  )
}
