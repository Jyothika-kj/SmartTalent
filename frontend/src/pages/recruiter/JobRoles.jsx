import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Button } from '../../components/common/Button'
import { Input } from '../../components/common/Input'
import { Badge } from '../../components/common/Badge'
import { Modal } from '../../components/common/Modal'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const JobRoles = () => {
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [modalType, setModalType] = useState('create')
  const [selectedJob, setSelectedJob] = useState(null)
  const [showJDModal, setShowJDModal] = useState(false)
  const [jdProfile, setJDProfile] = useState(null)
  const [formData, setFormData] = useState({
    title: '',
    department: '',
    min_experience: '',
    required_skills: '',
    job_description: '',
  })

  useEffect(() => {
    fetchJobs()
  }, [])

  const fetchJobs = async () => {
    try {
      const response = await axiosInstance.get('/jobs/')
      setJobs(response.data)
    } catch (err) {
      setError('Failed to load job roles')
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = () => {
    setModalType('create')
    setFormData({
      title: '',
      department: '',
      min_experience: '',
      required_skills: '',
      job_description: '',
    })
    setShowModal(true)
  }

  const handleEdit = (job) => {
    setModalType('edit')
    setSelectedJob(job)
    setFormData({
      title: job.title,
      department: job.department,
      min_experience: job.min_experience,
      required_skills: job.required_skills?.join(', ') || '',
      job_description: job.job_description,
    })
    setShowModal(true)
  }

  const handleViewJD = async (job) => {
    try {
      const response = await axiosInstance.get(`/jobs/${job.id}/jd-profile`)
      setJDProfile(response.data)
      setShowJDModal(true)
    } catch (err) {
      alert('Failed to load JD profile')
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const submitData = {
        ...formData,
        min_experience: parseInt(formData.min_experience),
        required_skills: formData.required_skills
          .split(',')
          .map(s => s.trim())
          .filter(s => s),
      }

      if (modalType === 'create') {
        await axiosInstance.post('/jobs/', submitData)
      } else {
        await axiosInstance.put(`/jobs/${selectedJob.id}`, submitData)
      }

      fetchJobs()
      setShowModal(false)
    } catch (err) {
      alert('Failed to save job role')
    }
  }

  const handleDelete = async (jobId) => {
    if (window.confirm('Are you sure you want to deactivate this job role?')) {
      try {
        await axiosInstance.delete(`/jobs/${jobId}`)
        fetchJobs()
      } catch (err) {
        alert('Failed to deactivate job role')
      }
    }
  }

  if (loading) return <Loader fullScreen />

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-heading font-bold text-primary-navy">Job Roles</h1>
            <p className="text-gray-600 font-body">Manage your active job positions</p>
          </div>
          <Button variant="primary" onClick={handleCreate} className="flex items-center gap-2">
            <span className="material-symbols-outlined">add</span>
            New Job Role
          </Button>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 gap-4">
          {jobs.map((job) => (
            <div key={job.id} className="card">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <h3 className="text-lg font-heading font-bold text-primary-navy">{job.title}</h3>
                  <p className="text-gray-600 text-sm font-body mb-2">{job.department}</p>
                  <div className="flex flex-wrap gap-2 mb-3">
                    <Badge variant="info">Min Exp: {job.min_experience} years</Badge>
                    <Badge variant="success">Skills: {job.required_skills?.length || 0}</Badge>
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => handleViewJD(job)}
                    className="flex items-center gap-1"
                  >
                    <span className="material-symbols-outlined text-sm">description</span>
                    JD Profile
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleEdit(job)}
                    className="flex items-center gap-1"
                  >
                    <span className="material-symbols-outlined text-sm">edit</span>
                  </Button>
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => handleDelete(job.id)}
                    className="flex items-center gap-1"
                  >
                    <span className="material-symbols-outlined text-sm">delete</span>
                  </Button>
                </div>
              </div>
            </div>
          ))}
        </div>

        <Modal
          isOpen={showModal}
          onClose={() => setShowModal(false)}
          title={modalType === 'create' ? 'Create Job Role' : 'Edit Job Role'}
          size="lg"
        >
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Job Title"
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              required
            />

            <Input
              label="Department"
              value={formData.department}
              onChange={(e) => setFormData({ ...formData, department: e.target.value })}
              required
            />

            <Input
              label="Minimum Experience (years)"
              type="number"
              value={formData.min_experience}
              onChange={(e) => setFormData({ ...formData, min_experience: e.target.value })}
              required
            />

            <Input
              label="Required Skills (comma-separated)"
              value={formData.required_skills}
              onChange={(e) => setFormData({ ...formData, required_skills: e.target.value })}
              required
            />

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Job Description
              </label>
              <textarea
                value={formData.job_description}
                onChange={(e) => setFormData({ ...formData, job_description: e.target.value })}
                rows="6"
                className="input-field"
                required
              />
            </div>

            <div className="flex gap-3">
              <Button type="submit" variant="primary" className="flex-1">
                {modalType === 'create' ? 'Create' : 'Update'}
              </Button>
              <Button
                type="button"
                variant="outline"
                className="flex-1"
                onClick={() => setShowModal(false)}
              >
                Cancel
              </Button>
            </div>
          </form>
        </Modal>

        <Modal
          isOpen={showJDModal}
          onClose={() => setShowJDModal(false)}
          title="JD Profile"
          size="xl"
        >
          {jdProfile && (
            <div className="space-y-4 text-sm font-body">
              <div>
                <p className="font-semibold text-gray-700">Title</p>
                <p>{jdProfile.title}</p>
              </div>
              <div>
                <p className="font-semibold text-gray-700">Department</p>
                <p>{jdProfile.department}</p>
              </div>
              <div>
                <p className="font-semibold text-gray-700">Min Experience</p>
                <p>{jdProfile.min_experience} years</p>
              </div>
              <div>
                <p className="font-semibold text-gray-700">Required Skills</p>
                <p>{jdProfile.required_skills?.join(', ')}</p>
              </div>
              <div>
                <p className="font-semibold text-gray-700">Description</p>
                <p className="whitespace-pre-wrap">{jdProfile.job_description}</p>
              </div>
            </div>
          )}
        </Modal>
      </div>
    </AppLayout>
  )
}
