import { useState, useEffect } from 'react'
import { AppLayout } from '../../components/layout/AppLayout'
import { Button } from '../../components/common/Button'
import { Input } from '../../components/common/Input'
import { Badge } from '../../components/common/Badge'
import { Loader } from '../../components/common/Loader'
import axiosInstance from '../../api/axiosInstance'

export const ResumeUpload = () => {
  const [jobs, setJobs] = useState([])
  const [selectedJobId, setSelectedJobId] = useState('')
  const [batchName, setBatchName] = useState('')
  const [files, setFiles] = useState([])
  const [uploadedBatch, setUploadedBatch] = useState(null)
  const [loading, setLoading] = useState(false)
  const [parsing, setParsing] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchJobs()
  }, [])

  const fetchJobs = async () => {
    try {
      const response = await axiosInstance.get('/jobs/')
      setJobs(response.data.filter(job => job.is_active))
    } catch (err) {
      setError('Failed to load jobs')
    }
  }

  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files)
    const validFiles = selectedFiles.filter(file => {
      const ext = file.name.split('.').pop().toLowerCase()
      return ['pdf', 'docx', 'jpg', 'jpeg', 'png'].includes(ext)
    })
    setFiles(validFiles)
  }

  const handleUpload = async (e) => {
    e.preventDefault()
    if (!selectedJobId || !batchName || files.length === 0) {
      setError('Please select a job, enter batch name, and upload files')
      return
    }

    setLoading(true)
    setError('')

    try {
      const formData = new FormData()
      formData.append('batch_name', batchName)
      files.forEach(file => {
        formData.append('files', file)
      })

      const response = await axiosInstance.post(
        `/resumes/upload/${selectedJobId}`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      )

      setUploadedBatch(response.data)
      setBatchName('')
      setFiles([])
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed')
    } finally {
      setLoading(false)
    }
  }

  const handleParse = async () => {
    if (!uploadedBatch) return

    setParsing(true)
    try {
      await axiosInstance.post(`/resumes/parse-batch/${uploadedBatch.batch_id}`)
      // Refetch the batch status
      const response = await axiosInstance.get(`/resumes/batch/${uploadedBatch.batch_id}`)
      setUploadedBatch(response.data)
    } catch (err) {
      setError('Parse failed')
    } finally {
      setParsing(false)
    }
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-heading font-bold text-primary-navy">Resume Parser</h1>
          <p className="text-gray-600 font-body">Upload and parse resumes for job roles</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        <div className="card">
          <h2 className="text-xl font-heading font-bold text-primary-navy mb-4">
            Upload Resumes
          </h2>

          <form onSubmit={handleUpload} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Job Role
              </label>
              <select
                value={selectedJobId}
                onChange={(e) => setSelectedJobId(e.target.value)}
                className="input-field"
                required
              >
                <option value="">-- Select a job --</option>
                {jobs.map(job => (
                  <option key={job.id} value={job.id}>
                    {job.title} - {job.department}
                  </option>
                ))}
              </select>
            </div>

            <Input
              label="Batch Name"
              value={batchName}
              onChange={(e) => setBatchName(e.target.value)}
              placeholder="e.g., Q1 2024 Python Developers"
              required
            />

            <div className="border-2 border-dashed border-border rounded-lg p-8 text-center">
              <span className="material-symbols-outlined text-5xl text-gray-400 block mb-2">
                upload_file
              </span>
              <p className="text-gray-600 font-body mb-2">
                Drag and drop files here or click to select
              </p>
              <p className="text-xs text-gray-500 mb-4">
                Supported: PDF, DOCX, JPG, JPEG, PNG
              </p>
              <input
                type="file"
                multiple
                onChange={handleFileChange}
                accept=".pdf,.docx,.jpg,.jpeg,.png"
                className="hidden"
                id="file-input"
              />
              <label htmlFor="file-input">
                <Button as="span" variant="outline">
                  Select Files
                </Button>
              </label>

              {files.length > 0 && (
                <div className="mt-4">
                  <p className="font-medium text-gray-700 mb-2">
                    {files.length} file(s) selected:
                  </p>
                  <ul className="text-sm text-gray-600">
                    {files.map((file, idx) => (
                      <li key={idx}>{file.name}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <Button
              type="submit"
              variant="primary"
              disabled={loading}
              className="w-full"
            >
              {loading ? 'Uploading...' : 'Upload Resumes'}
            </Button>
          </form>
        </div>

        {uploadedBatch && (
          <div className="card">
            <h2 className="text-xl font-heading font-bold text-primary-navy mb-4">
              Batch: {uploadedBatch.batch_name}
            </h2>

            <div className="grid grid-cols-3 gap-4 mb-4">
              <div className="p-4 bg-blue-50 rounded-lg">
                <p className="text-gray-600 text-sm font-body">Total Files</p>
                <p className="text-2xl font-bold text-primary-navy">{uploadedBatch.total_files}</p>
              </div>
              <div className="p-4 bg-green-50 rounded-lg">
                <p className="text-gray-600 text-sm font-body">Parsed</p>
                <p className="text-2xl font-bold text-green-600">{uploadedBatch.parsed_count || 0}</p>
              </div>
              <div className="p-4 bg-red-50 rounded-lg">
                <p className="text-gray-600 text-sm font-body">Failed</p>
                <p className="text-2xl font-bold text-red-600">{uploadedBatch.failed_count || 0}</p>
              </div>
            </div>

            {uploadedBatch.parsed_count < uploadedBatch.total_files && (
              <Button
                variant="secondary"
                onClick={handleParse}
                disabled={parsing}
                className="w-full"
              >
                {parsing ? 'Parsing...' : 'Parse Batch'}
              </Button>
            )}

            <div className="mt-6 overflow-x-auto">
              <table className="w-full text-sm font-body">
                <thead className="bg-gray-50 border-b border-border">
                  <tr>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">File Name</th>
                    <th className="px-4 py-2 text-left text-gray-700 font-semibold">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {uploadedBatch.files?.map((file, idx) => (
                    <tr key={idx} className="border-b border-border hover:bg-gray-50">
                      <td className="px-4 py-2">{file.filename}</td>
                      <td className="px-4 py-2">
                        <Badge
                          variant={
                            file.status === 'COMPLETED'
                              ? 'success'
                              : file.status === 'FAILED'
                              ? 'danger'
                              : 'warning'
                          }
                        >
                          {file.status}
                        </Badge>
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
