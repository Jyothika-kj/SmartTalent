import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Badge } from '../../components/common/Badge'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const AdminResumeUploads = () => {
  const [uploads, setUploads] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchUploads()
  }, [])

  const fetchUploads = async () => {
    try {
      const response = await axiosInstance.get('/admin/resume-uploads')
      setUploads(response.data)
    } catch (err) {
      setError('Failed to load resume uploads')
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <Loader fullScreen />

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Resume Uploads</h1>
          <p className="text-gray-600 font-body">View all resume batch uploads</p>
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
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Batch Name</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Recruiter</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Job</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Total</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Parsed</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Failed</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Date</th>
              </tr>
            </thead>
            <tbody>
              {uploads.map((upload) => (
                <tr key={upload.id} className="border-b border-border hover:bg-gray-50">
                  <td className="px-4 py-2 font-semibold">{upload.batch_name}</td>
                  <td className="px-4 py-2">{upload.recruiter_name}</td>
                  <td className="px-4 py-2">{upload.job_title}</td>
                  <td className="px-4 py-2">
                    <Badge variant="info">{upload.total_files}</Badge>
                  </td>
                  <td className="px-4 py-2">
                    <Badge variant="success">{upload.parsed_files}</Badge>
                  </td>
                  <td className="px-4 py-2">
                    <Badge variant="danger">{upload.failed_files}</Badge>
                  </td>
                  <td className="px-4 py-2 text-xs">
                    {new Date(upload.created_at).toLocaleDateString()}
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
