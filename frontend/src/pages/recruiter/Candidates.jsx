import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Modal } from '../../components/common/Modal'
import { Button } from '../../components/common/Button'
import { Badge } from '../../components/common/Badge'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const Candidates = () => {
  const [jobs, setJobs] = useState([])
  const [selectedJobId, setSelectedJobId] = useState('')
  const [candidates, setCandidates] = useState([])
  const [loading, setLoading] = useState(false)
  const [selectedCandidate, setSelectedCandidate] = useState(null)
  const [showModal, setShowModal] = useState(false)

  useEffect(() => {
    fetchJobs()
  }, [])

  useEffect(() => {
    if (selectedJobId) {
      fetchCandidates()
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

  const fetchCandidates = async () => {
    setLoading(true)
    try {
      const response = await axiosInstance.get(`/candidates/job/${selectedJobId}`)
      setCandidates(response.data)
    } catch (err) {
      console.error('Failed to load candidates', err)
    } finally {
      setLoading(false)
    }
  }

  const handleViewDetails = async (candidate) => {
    try {
      const response = await axiosInstance.get(`/candidates/${candidate.id}`)
      setSelectedCandidate(response.data)
      setShowModal(true)
    } catch (err) {
      alert('Failed to load candidate details')
    }
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Candidates</h1>
          <p className="text-gray-600 font-body">View candidates for each job role</p>
        </div>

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
                {job.title} - {job.department}
              </option>
            ))}
          </select>
        </div>

        {loading ? (
          <Loader />
        ) : selectedJobId && candidates.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-gray-600 font-body">No candidates found for this job</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4">
            {candidates.map(candidate => (
              <div key={candidate.id} className="card hover:shadow-lg transition-shadow">
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <h3 className="text-lg font-heading font-bold text-primary-navy">
                      {candidate.name}
                    </h3>
                    <p className="text-gray-600 text-sm font-body">{candidate.email}</p>
                    <p className="text-gray-600 text-sm font-body">{candidate.phone}</p>

                    <div className="mt-3 space-y-2">
                      <p className="text-sm font-body">
                        <span className="font-semibold">Experience:</span> {candidate.experience_years} years
                      </p>
                      {candidate.domain && (
                        <p className="text-sm font-body">
                          <span className="font-semibold">Domain:</span> {candidate.domain}
                        </p>
                      )}
                      {candidate.top_skills && candidate.top_skills.length > 0 && (
                        <div>
                          <p className="text-sm font-semibold mb-1">Top Skills:</p>
                          <div className="flex flex-wrap gap-2">
                            {candidate.top_skills.slice(0, 5).map((skill, idx) => (
                              <Badge key={idx} variant="info">{skill}</Badge>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                  <Button
                    variant="primary"
                    size="sm"
                    onClick={() => handleViewDetails(candidate)}
                  >
                    View Details
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}

        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title={selectedCandidate?.name || 'Candidate Details'}
          size="xl"
        >
          {selectedCandidate && (
            <div className="space-y-4 text-sm font-body">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="font-semibold text-gray-700">Email</p>
                  <p>{selectedCandidate.email}</p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Phone</p>
                  <p>{selectedCandidate.phone}</p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Experience</p>
                  <p>{selectedCandidate.experience_years} years</p>
                </div>
                <div>
                  <p className="font-semibold text-gray-700">Domain</p>
                  <p>{selectedCandidate.domain || 'N/A'}</p>
                </div>
              </div>

              {selectedCandidate.top_skills && selectedCandidate.top_skills.length > 0 && (
                <div>
                  <p className="font-semibold text-gray-700 mb-2">Skills</p>
                  <div className="flex flex-wrap gap-2">
                    {selectedCandidate.top_skills.map((skill, idx) => (
                      <Badge key={idx} variant="secondary">{skill}</Badge>
                    ))}
                  </div>
                </div>
              )}

              {selectedCandidate.raw_resume_text && (
                <div>
                  <p className="font-semibold text-gray-700 mb-2">Resume Preview</p>
                  <div className="bg-gray-50 p-3 rounded-lg max-h-48 overflow-y-auto text-xs">
                    {selectedCandidate.raw_resume_text.substring(0, 500)}...
                  </div>
                </div>
              )}

              {selectedCandidate.parsed_profile_json && (
                <div>
                  <p className="font-semibold text-gray-700 mb-2">Parsed Profile</p>
                  <pre className="bg-gray-50 p-3 rounded-lg max-h-48 overflow-y-auto text-xs">
                    {JSON.stringify(selectedCandidate.parsed_profile_json, null, 2).substring(0, 500)}...
                  </pre>
                </div>
              )}
            </div>
          )}
        </Modal>
      </div>
    </AppLayout>
  )
}
