import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { StatCard } from '../../components/common/StatCard'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const RecruiterDashboard = () => {
  const [dashboard, setDashboard] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const response = await axiosInstance.get('/recruiter/dashboard')
        setDashboard(response.data)
      } catch (err) {
        setError('Failed to load dashboard')
        console.error(err)
      } finally {
        setLoading(false)
      }
    }

    fetchDashboard()
  }, [])

  if (loading) return <Loader fullScreen />
  if (error) return <div className="p-6 text-red-500">{error}</div>

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Dashboard</h1>
          <p className="text-gray-600 font-body">Welcome back to TalentEngine</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <StatCard
            title="Total Job Roles"
            value={dashboard?.total_job_roles || 0}
            icon="work"
            color="primary"
          />
          <StatCard
            title="Total Resumes"
            value={dashboard?.total_resumes || 0}
            icon="upload_file"
            color="secondary"
          />
          <StatCard
            title="Parsed Resumes"
            value={dashboard?.parsed_resumes || 0}
            icon="check_circle"
            color="green"
          />
          <StatCard
            title="Failed Resumes"
            value={dashboard?.failed_resumes || 0}
            icon="error"
            color="red"
          />
          <StatCard
            title="Total Candidates"
            value={dashboard?.total_candidates || 0}
            icon="groups"
            color="blue"
          />
          <StatCard
            title="Shortlisted"
            value={dashboard?.shortlisted_candidates || 0}
            icon="star"
            color="yellow"
          />
        </div>

        {dashboard?.top_talent && dashboard.top_talent.length > 0 && (
          <div className="card">
            <h2 className="text-xl font-heading font-bold text-primary-navy mb-4">
              Top Talent
            </h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm font-body">
                <thead className="bg-gray-50 border-b border-border">
                  <tr>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">Name</th>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">Email</th>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">Score</th>
                  </tr>
                </thead>
                <tbody>
                  {dashboard.top_talent.map((candidate) => (
                    <tr key={candidate.id} className="border-b border-border hover:bg-gray-50">
                      <td className="px-4 py-2">{candidate.name}</td>
                      <td className="px-4 py-2">{candidate.email}</td>
                      <td className="px-4 py-2">
                        <span className="font-semibold text-secondary-teal">
                          {(candidate.compatibility_score * 100).toFixed(1)}%
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}
