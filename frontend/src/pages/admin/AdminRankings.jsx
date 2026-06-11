import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Badge } from '../../components/common/Badge'
import { Modal } from '../../components/common/Modal'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const AdminRankings = () => {
  const [rankings, setRankings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedRanking, setSelectedRanking] = useState(null)
  const [showModal, setShowModal] = useState(false)

  useEffect(() => {
    fetchRankings()
  }, [])

  const fetchRankings = async () => {
    try {
      const response = await axiosInstance.get('/admin/rankings')
      setRankings(response.data?.rankings || [])
    } catch (err) {
      setError('Failed to load rankings')
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <Loader fullScreen />

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Rankings</h1>
          <p className="text-gray-600 font-body">View all ranking results</p>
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
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Candidate</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Job</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Score</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Status</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Skill</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Exp</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Edu</th>
                <th className="px-4 py-2 text-left text-gray-700 font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody>
              {rankings.map((ranking) => (
                <tr key={ranking.id} className="border-b border-border hover:bg-gray-50">
                  <td className="px-4 py-2">{ranking.candidate_name}</td>
                  <td className="px-4 py-2">{ranking.job_title}</td>
                  <td className="px-4 py-2">
                    <span className="font-semibold text-secondary-teal">
                      {(ranking.compatibility_score * 100).toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-4 py-2">
                    <Badge
                      variant={
                        ranking.status === 'SHORTLISTED'
                          ? 'success'
                          : ranking.status === 'HOLD'
                          ? 'warning'
                          : 'danger'
                      }
                    >
                      {ranking.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-2">
                    {(ranking.skill_score * 100).toFixed(0)}%
                  </td>
                  <td className="px-4 py-2">
                    {(ranking.experience_score * 100).toFixed(0)}%
                  </td>
                  <td className="px-4 py-2">
                    {(ranking.education_score * 100).toFixed(0)}%
                  </td>
                  <td className="px-4 py-2">
                    <button
                      onClick={() => {
                        setSelectedRanking(ranking)
                        setShowModal(true)
                      }}
                      className="text-secondary-teal hover:underline text-xs font-medium"
                    >
                      Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title={selectedRanking?.candidate_name || 'Ranking Details'}
          size="xl"
        >
          {selectedRanking && (
            <div className="space-y-4 text-sm font-body">
              <div className="grid grid-cols-3 gap-4">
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
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <p className="font-semibold text-gray-700">Project Score</p>
                  <p className="text-lg text-primary-navy font-bold">
                    {(selectedRanking.project_score * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Education Score</p>
                  <p className="text-lg text-primary-navy font-bold">
                    {(selectedRanking.education_score * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Resume Quality</p>
                  <p className="text-lg text-primary-navy font-bold">
                    {(selectedRanking.resume_quality_score * 100).toFixed(1)}%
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
