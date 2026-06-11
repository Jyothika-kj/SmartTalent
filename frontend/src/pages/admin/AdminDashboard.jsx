import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { StatCard } from '../../components/common/StatCard'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const AdminDashboard = () => {
  const [dashboard, setDashboard] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const response = await axiosInstance.get('/admin/dashboard')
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
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Admin Dashboard</h1>
          <p className="text-gray-600 font-body">Platform overview and statistics</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <StatCard
            title="Total Recruiters"
            value={dashboard?.total_recruiters || 0}
            icon="group"
            color="primary"
          />
          <StatCard
            title="Total Job Roles"
            value={dashboard?.total_job_roles || 0}
            icon="work"
            color="secondary"
          />
          <StatCard
            title="Active Roles"
            value={dashboard?.active_job_roles || 0}
            icon="check_circle"
            color="green"
          />
          <StatCard
            title="Total Resumes"
            value={dashboard?.total_resumes || 0}
            icon="upload_file"
            color="blue"
          />
          <StatCard
            title="Parsed Resumes"
            value={dashboard?.parsed_resumes || 0}
            icon="verified"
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
            title="Ranked Candidates"
            value={dashboard?.total_ranked_candidates || 0}
            icon="leaderboard"
            color="primary"
          />
          <StatCard
            title="Shortlisted"
            value={dashboard?.shortlisted_count || 0}
            icon="star"
            color="yellow"
          />
          <StatCard
            title="On Hold"
            value={dashboard?.hold_count || 0}
            icon="schedule"
            color="yellow"
          />
          <StatCard
            title="Rejected"
            value={dashboard?.rejected_count || 0}
            icon="close"
            color="red"
          />
        </div>

        {dashboard?.recent_jobs && dashboard.recent_jobs.length > 0 && (
          <div className="card">
            <h2 className="text-xl font-heading font-bold text-primary-navy mb-4">
              Recent Job Roles
            </h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm font-body">
                <thead className="bg-gray-50 border-b border-border">
                  <tr>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">Title</th>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">Department</th>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">Candidates</th>
                  </tr>
                </thead>
                <tbody>
                  {dashboard.recent_jobs.map((job) => (
                    <tr key={job.id} className="border-b border-border hover:bg-gray-50">
                      <td className="px-4 py-2">{job.title}</td>
                      <td className="px-4 py-2">{job.department}</td>
                      <td className="px-4 py-2 font-semibold text-secondary-teal">
                        {job.candidate_count || 0}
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
