import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Badge } from '../../components/common/Badge'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const AdminCandidates = () => {
  const [candidates, setCandidates] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchTerm, setSearchTerm] = useState('')

  useEffect(() => {
    fetchCandidates()
  }, [])

  const fetchCandidates = async () => {
    try {
      const response = await axiosInstance.get('/admin/candidates')
      setCandidates(response.data)
    } catch (err) {
      setError('Failed to load candidates')
    } finally {
      setLoading(false)
    }
  }

  const filteredCandidates = candidates.filter(candidate =>
    candidate.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    candidate.email.toLowerCase().includes(searchTerm.toLowerCase())
  )

  if (loading) return <Loader fullScreen />

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Candidates</h1>
          <p className="text-gray-600 font-body">View all candidates across all jobs</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        <div className="card">
          <input
            type="text"
            placeholder="Search by name or email..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="input-field"
          />
        </div>

        <div className="card overflow-x-auto">
          <table className="w-full text-sm font-body">
            <thead className="bg-gray-50 border-b border-border">
              <tr>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Name</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Email</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Job</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Experience</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Skills</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Score</th>
              </tr>
            </thead>
            <tbody>
              {filteredCandidates.map((candidate) => (
                <tr key={candidate.id} className="border-b border-border hover:bg-gray-50">
                  <td className="px-4 py-2">{candidate.name}</td>
                  <td className="px-4 py-2 text-xs">{candidate.email}</td>
                  <td className="px-4 py-2">{candidate.job_title}</td>
                  <td className="px-4 py-2">{candidate.experience_years} yrs</td>
                  <td className="px-4 py-2 text-xs">
                    <Badge variant="info">
                      {candidate.top_skills?.length || 0}
                    </Badge>
                  </td>
                  <td className="px-4 py-2">
                    {candidate.compatibility_score ? (
                      <span className="font-semibold text-secondary-teal">
                        {(candidate.compatibility_score * 100).toFixed(1)}%
                      </span>
                    ) : (
                      'N/A'
                    )}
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
