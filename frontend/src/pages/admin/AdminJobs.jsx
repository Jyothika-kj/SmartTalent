import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Badge } from '../../components/common/Badge'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const AdminJobs = () => {
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchJobs()
  }, [])

  const fetchJobs = async () => {
    try {
      const response = await axiosInstance.get('/admin/jobs')
      setJobs(response.data)
    } catch (err) {
      setError('Failed to load jobs')
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <Loader fullScreen />

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Job Roles</h1>
          <p className="text-gray-600 font-body">View all active job roles</p>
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
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Title</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Department</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Recruiter</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Candidates</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Resumes</th>
              </tr>
            </thead>
            <tbody>
              {jobs.map((job) => (
                <tr key={job.id} className="border-b border-border hover:bg-gray-50">
                  <td className="px-4 py-2 font-semibold">{job.title}</td>
                  <td className="px-4 py-2">{job.department}</td>
                  <td className="px-4 py-2">
                    <div>
                      <p className="font-medium">{job.recruiter_name}</p>
                      <p className="text-xs text-gray-600">{job.recruiter_email}</p>
                    </div>
                  </td>
                  <td className="px-4 py-2">
                    <Badge variant="info">{job.candidate_count || 0}</Badge>
                  </td>
                  <td className="px-4 py-2">
                    <Badge variant="secondary">{job.resume_count || 0}</Badge>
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
