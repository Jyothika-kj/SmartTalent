import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Button } from '../../components/common/Button'
import { Badge } from '../../components/common/Badge'
import { Modal } from '../../components/common/Modal'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const Ranking = () => {
  const [jobs, setJobs] = useState([])
  const [selectedJobId, setSelectedJobId] = useState('')
  const [rankings, setRankings] = useState([])
  const [loading, setLoading] = useState(false)
  const [ranking, setRanking] = useState(false)
  const [minScore, setMinScore] = useState(0)
  const [statusFilter, setStatusFilter] = useState('ALL')
  const [selectedRanking, setSelectedRanking] = useState(null)
  const [showModal, setShowModal] = useState(false)

  useEffect(() => {
    fetchJobs()
  }, [])

  useEffect(() => {
    if (selectedJobId) {
      fetchRankings()
    }
  }, [selectedJobId])

  const fetchJobs = async () => {
    try {
      const response = await axiosInstance.get('/jobs/')
      setJobs(response.data.filter(job => job.is_active))
    } catch (err) {
      console.error('Failed to load jobs', err)
    }
  }

  const normalizeRanking = (item) => ({
    ...item,
    matched_skills: typeof item.matched_skills === 'string'
      ? JSON.parse(item.matched_skills || '[]')
      : item.matched_skills || [],
    missing_skills: typeof item.missing_skills === 'string'
      ? JSON.parse(item.missing_skills || '[]')
      : item.missing_skills || [],
  })

  const fetchRankings = async () => {
    setLoading(true)
    try {
      const response = await axiosInstance.get(`/ranking/${selectedJobId}`)
      const rankedCandidates = response.data?.ranked_candidates || []
      setRankings(rankedCandidates.map(normalizeRanking))
    } catch (err) {
      console.error('Failed to load rankings', err)
    } finally {
      setLoading(false)
    }
  }

  const handleRunRanking = async () => {
    if (!selectedJobId) {
      alert('Please select a job role')
      return
    }
    setRanking(true)
    try {
      await axiosInstance.post(`/ranking/run/${selectedJobId}`)
      fetchRankings()
    } catch (err) {
      alert('Failed to run ranking')
    } finally {
      setRanking(false)
    }
  }

  const handleStatusUpdate = async (rankingId, newStatus) => {
    try {
      await axiosInstance.put(`/ranking/status/${rankingId}`, {
        status: newStatus,
      })
      fetchRankings()
    } catch (err) {
      alert('Failed to update status')
    }
  }

  const handleExport = async () => {
    try {
      const response = await axiosInstance.get(`/export/ranking/${selectedJobId}`, {
        responseType: 'blob',
      })
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `ranking-${selectedJobId}.csv`)
      document.body.appendChild(link)
      link.click()
      link.parentElement.removeChild(link)
    } catch (err) {
      alert('Failed to export')
    }
  }

  const filteredRankings = rankings.filter(r => {
    const scoreMatch = (r.compatibility_score * 100) >= minScore
    const statusMatch = statusFilter === 'ALL' || r.status === statusFilter
    return scoreMatch && statusMatch
  })

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Ranking</h1>
          <p className="text-gray-600 font-body">AI-powered candidate ranking and evaluation</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="card">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select Job Role
            </label>
            <select
              value={selectedJobId}
              onChange={(e) => setSelectedJobId(e.target.value)}
              className="input-field"
            >
              <option value="">-- Select a job --</option>
              {jobs.map(job => (
                <option key={job.id} value={job.id}>
                  {job.title}
                </option>
              ))}
            </select>
          </div>

          <Button
            variant="primary"
            onClick={handleRunRanking}
            disabled={!selectedJobId || ranking}
            className="self-end flex items-center gap-2 justify-center"
          >
            <span className="material-symbols-outlined">play_arrow</span>
            {ranking ? 'Running...' : 'Run Ranking'}
          </Button>

          <Button
            variant="secondary"
            onClick={handleExport}
            disabled={!selectedJobId || rankings.length === 0}
            className="self-end flex items-center gap-2 justify-center"
          >
            <span className="material-symbols-outlined">download</span>
            Export All
          </Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="card">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Minimum Score (%)
            </label>
            <input
              type="range"
              min="0"
              max="100"
              value={minScore}
              onChange={(e) => setMinScore(parseInt(e.target.value))}
              className="w-full"
            />
            <p className="text-sm text-gray-600 mt-1">{minScore}%</p>
          </div>

          <div className="card">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Status Filter
            </label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="input-field"
            >
              <option value="ALL">All</option>
              <option value="SHORTLISTED">Shortlisted</option>
              <option value="HOLD">Hold</option>
              <option value="REJECTED">Rejected</option>
            </select>
          </div>
        </div>

        {loading ? (
          <Loader />
        ) : filteredRankings.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-gray-600 font-body">
              {rankings.length === 0 ? 'No rankings yet. Click "Run Ranking" to start.' : 'No results match your filters.'}
            </p>
          </div>
        ) : (
          <div className="card overflow-x-auto">
            <table className="w-full text-sm font-body">
              <thead className="bg-gray-50 border-b border-border">
                <tr>
                  <th className="px-4 py-2 text-left text-gray-700 font-semibold">Rank</th>
                  <th className="px-4 py-2 text-left text-gray-700 font-semibold">Name</th>
                  <th className="px-4 py-2 text-left text-gray-700 font-semibold">Email</th>
                  <th className="px-4 py-2 text-left text-gray-700 font-semibold">Score</th>
                  <th className="px-4 py-2 text-left text-gray-700 font-semibold">Skills</th>
                  <th className="px-4 py-2 text-left text-gray-700 font-semibold">Status</th>
                  <th className="px-4 py-2 text-left text-gray-700 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredRankings.map((item, idx) => (
                  <tr key={item.id} className="border-b border-border hover:bg-gray-50">
                    <td className="px-4 py-2 font-semibold text-primary-navy">{idx + 1}</td>
                    <td className="px-4 py-2">{item.candidate_name}</td>
                    <td className="px-4 py-2 text-xs">{item.candidate_email}</td>
                    <td className="px-4 py-2">
                      <span className="font-semibold text-secondary-teal">
                        {(item.compatibility_score * 100).toFixed(1)}%
                      </span>
                    </td>
                    <td className="px-4 py-2 text-xs">
                      <button
                        onClick={() => {
                          setSelectedRanking(item)
                          setShowModal(true)
                        }}
                        className="text-secondary-teal hover:underline"
                      >
                        View Details
                      </button>
                    </td>
                    <td className="px-4 py-2">
                      <Badge
                        variant={
                          item.status === 'SHORTLISTED'
                            ? 'success'
                            : item.status === 'HOLD'
                            ? 'warning'
                            : 'danger'
                        }
                      >
                        {item.status}
                      </Badge>
                    </td>
                    <td className="px-4 py-2">
                      <div className="flex gap-1">
                        <button
                          onClick={() => handleStatusUpdate(item.id, 'SHORTLISTED')}
                          className="px-2 py-1 bg-green-50 text-green-700 text-xs rounded hover:bg-green-100"
                        >
                          S
                        </button>
                        <button
                          onClick={() => handleStatusUpdate(item.id, 'HOLD')}
                          className="px-2 py-1 bg-yellow-50 text-yellow-700 text-xs rounded hover:bg-yellow-100"
                        >
                          H
                        </button>
                        <button
                          onClick={() => handleStatusUpdate(item.id, 'REJECTED')}
                          className="px-2 py-1 bg-red-50 text-red-700 text-xs rounded hover:bg-red-100"
                        >
                          R
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title={selectedRanking?.candidate_name || 'Ranking Details'}
          size="xl"
        >
          {selectedRanking && (
            <div className="space-y-4 text-sm font-body">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="font-semibold text-gray-700">Compatibility</p>
                  <p className="text-lg text-secondary-teal font-bold">
                    {(selectedRanking.compatibility_score * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Skill Score</p>
                  <p className="text-lg text-primary-navy font-bold">
                    {(selectedRanking.skill_score * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Experience Score</p>
                  <p className="text-lg text-primary-navy font-bold">
                    {(selectedRanking.experience_score * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Education Score</p>
                  <p className="text-lg text-primary-navy font-bold">
                    {(selectedRanking.education_score * 100).toFixed(1)}%
                  </p>
                </div>
              </div>

              {selectedRanking.matched_skills && selectedRanking.matched_skills.length > 0 && (
                <div>
                  <p className="font-semibold text-gray-700 mb-2">Matched Skills</p>
                  <div className="flex flex-wrap gap-2">
                    {selectedRanking.matched_skills.map((skill, idx) => (
                      <Badge key={idx} variant="success">{skill}</Badge>
                    ))}
                  </div>
                </div>
              )}

              {selectedRanking.missing_skills && selectedRanking.missing_skills.length > 0 && (
                <div>
                  <p className="font-semibold text-gray-700 mb-2">Missing Skills</p>
                  <div className="flex flex-wrap gap-2">
                    {selectedRanking.missing_skills.map((skill, idx) => (
                      <Badge key={idx} variant="danger">{skill}</Badge>
                    ))}
                  </div>
                </div>
              )}

              {selectedRanking.ai_justification && (
                <div>
                  <p className="font-semibold text-gray-700 mb-2">AI Justification</p>
                  <p className="text-gray-600 whitespace-pre-wrap">
                    {selectedRanking.ai_justification}
                  </p>
                </div>
              )}
            </div>
          )}
        </Modal>
      </div>
    </AppLayout>
  )
}
