export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

export const USER_ROLES = {
  RECRUITER: 'recruiter',
  ADMIN: 'admin',
}

export const RESUME_STATUS = {
  PENDING: 'PENDING',
  COMPLETED: 'COMPLETED',
  FAILED: 'FAILED',
}

export const RANKING_STATUS = {
  SHORTLISTED: 'SHORTLISTED',
  HOLD: 'HOLD',
  REJECTED: 'REJECTED',
}
