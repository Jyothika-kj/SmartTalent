import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Button } from '../../components/common/Button'
import { Badge } from '../../components/common/Badge'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const Shortlisted = () => {
  const [jobs, setJobs] = useState([])
  const [selectedJobId, setSelectedJobId] = useState('')
  const [shortlisted, setShortlisted] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchJobs()
  }, [])

  useEffect(() => {
    if (selectedJobId) {
      fetchShortlisted()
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

  const fetchShortlisted = async () => {
    setLoading(true)
    try {
      const response = await axiosInstance.get(`/ranking/shortlisted/${selectedJobId}`)
      setShortlisted(response.data?.shortlisted_candidates || [])
    } catch (err) {
      console.error('Failed to load shortlisted', err)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async () => {
    try {
      const response = await axiosInstance.get(`/export/shortlisted/${selectedJobId}`, {
        responseType: 'blob',
      })
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `shortlisted-${selectedJobId}.csv`)
      document.body.appendChild(link)
      link.click()
      link.parentElement.removeChild(link)
    } catch (err) {
      alert('Failed to export')
    }
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Shortlisted</h1>
          <p className="text-gray-600 font-body">View and manage shortlisted candidates</p>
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
            variant="secondary"
            onClick={handleExport}
            disabled={!selectedJobId || shortlisted.length === 0}
            className="self-end flex items-center gap-2 justify-center"
          >
            <span className="material-symbols-outlined">download</span>
            Export
          </Button>

          <Button
            variant="outline"
            onClick={() => window.location.href = '/ranking'}
            className="self-end flex items-center gap-2 justify-center"
          >
            <span className="material-symbols-outlined">arrow_back</span>
            To Ranking
          </Button>
        </div>

        {loading ? (
          <Loader />
        ) : shortlisted.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-gray-600 font-body">
              No shortlisted candidates for this job yet.
            </p>
          </div>
        ) : (
          <div>
            <div className="card mb-4 p-4 bg-secondary-light bg-opacity-10 border border-secondary-teal">
              <p className="text-primary-navy font-semibold">
                Total Shortlisted: <span className="text-xl">{shortlisted.length}</span>
              </p>
            </div>

            <div className="grid grid-cols-1 gap-4">
              {shortlisted.map((candidate, idx) => (
                <div key={candidate.id} className="card hover:shadow-lg transition-shadow">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-2xl font-heading font-bold text-primary-navy">
                          #{idx + 1}
                        </span>
                        <h3 className="text-lg font-heading font-bold text-primary-navy">
                          {candidate.candidate_name}
                        </h3>
                      </div>
                      <p className="text-gray-600 text-sm font-body">{candidate.candidate_email}</p>

                      <div className="mt-3 space-y-2">
                        <p className="text-sm font-body">
                          <span className="font-semibold">Compatibility Score:</span>{' '}
                          <span className="text-lg text-secondary-teal font-bold">
                            {(candidate.compatibility_score * 100).toFixed(1)}%
                          </span>
                        </p>

                        {candidate.matched_skills && candidate.matched_skills.length > 0 && (
                          <div>
                            <p className="text-sm font-semibold mb-1">Matched Skills:</p>
                            <div className="flex flex-wrap gap-2">
                              {candidate.matched_skills.slice(0, 5).map((skill, idx) => (
                                <Badge key={idx} variant="success">{skill}</Badge>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}
