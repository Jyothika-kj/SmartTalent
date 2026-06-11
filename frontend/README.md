# TalentEngine Frontend

Smart Talent Selection Engine - HR-tech SaaS Dashboard built with React + Vite + Tailwind CSS

## Features

- **Authentication**: Login/Register for recruiters and admin users
- **Recruiter Dashboard**: Overview of jobs, resumes, candidates, and rankings
- **Job Role Management**: Create, edit, and manage job positions
- **Resume Parser**: Upload and batch parse resumes with AI parsing
- **Candidate Pool**: View and manage candidates with detailed profiles
- **AI Ranking**: Smart candidate ranking with AI-generated justifications
- **Admin Dashboard**: Platform-wide statistics and management
- **Responsive Design**: Mobile-first, fully responsive UI
- **Real-time API Integration**: Direct connection to FastAPI backend

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **React Router DOM** - Client-side routing
- **Axios** - HTTP client with JWT middleware
- **Material Symbols** - Icon library

## Setup Instructions

### Prerequisites

- Node.js 16+ and npm

### Installation

1. Clone or navigate to the frontend folder
   ```bash
   cd frontend
   ```

2. Install dependencies
   ```bash
   npm install
   ```

3. Create `.env` file (copy from `.env.example`)
   ```bash
   cp .env.example .env
   ```

4. Update API base URL if needed
   ```env
   VITE_API_BASE_URL=http://127.0.0.1:8000
   ```

### Running the Development Server

```bash
npm run dev
```

The app will open automatically at `http://localhost:5173`

### Building for Production

```bash
npm run build
```

This generates optimized files in the `dist/` folder.

## Project Structure

```
frontend/
├── src/
│   ├── api/
│   │   └── axiosInstance.js          # Axios config with JWT middleware
│   ├── components/
│   │   ├── common/
│   │   │   ├── Badge.jsx              # Badge component
│   │   │   ├── Button.jsx             # Button component
│   │   │   ├── Input.jsx              # Input field component
│   │   │   ├── Loader.jsx             # Loading spinner
│   │   │   ├── Modal.jsx              # Modal dialog
│   │   │   └── StatCard.jsx           # Statistics card
│   │   └── layout/
│   │       ├── AppLayout.jsx          # Main app layout wrapper
│   │       ├── Sidebar.jsx            # Desktop navigation sidebar
│   │       ├── Navbar.jsx             # Top navigation bar
│   │       ├── BottomNav.jsx          # Mobile bottom navigation
│   │       └── ProtectedRoute.jsx     # Route protection wrapper
│   ├── context/
│   │   └── AuthContext.jsx            # Authentication context
│   ├── pages/
│   │   ├── auth/
│   │   │   ├── Login.jsx              # Login page
│   │   │   └── Register.jsx           # Registration page
│   │   ├── recruiter/
│   │   │   ├── RecruiterDashboard.jsx # Recruiter dashboard
│   │   │   ├── JobRoles.jsx           # Job management
│   │   │   ├── ResumeUpload.jsx       # Resume upload & parsing
│   │   │   ├── Candidates.jsx         # Candidate pool
│   │   │   ├── Ranking.jsx            # AI ranking
│   │   │   └── Shortlisted.jsx        # Shortlisted candidates
│   │   └── admin/
│   │       ├── AdminDashboard.jsx     # Admin dashboard
│   │       ├── Recruiters.jsx         # Recruiter management
│   │       ├── AdminJobs.jsx          # Job overview
│   │       ├── AdminCandidates.jsx    # Candidate overview
│   │       ├── AdminResumeUploads.jsx # Upload batches
│   │       └── AdminRankings.jsx      # Ranking overview
│   ├── utils/
│   │   └── constants.js               # Constants and API URLs
│   ├── App.jsx                        # Main app with routes
│   ├── main.jsx                       # React entry point
│   └── index.css                      # Global styles
├── public/
│   └── index.html                     # HTML template
├── package.json
├── vite.config.js
├── tailwind.config.js
├── postcss.config.js
├── .env.example
└── README.md
```

## UI Design

- **Colors**: Navy (#000613), Teal (#006b58), Mint (#6cf7d4)
- **Typography**: Manrope for headings, Inter for body
- **Components**: Rounded corners (16px), soft shadows, light backgrounds
- **Responsive**: Mobile-first approach with desktop sidebar

## API Endpoints Used

### Authentication
- `POST /auth/register` - Register recruiter
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user

### Recruiter Endpoints
- `GET /recruiter/dashboard` - Dashboard stats
- `GET /jobs/` - List job roles
- `POST /jobs/` - Create job role
- `PUT /jobs/{job_id}` - Update job role
- `DELETE /jobs/{job_id}` - Deactivate job
- `GET /jobs/{job_id}/jd-profile` - Get JD profile
- `POST /resumes/upload/{job_id}` - Upload resumes
- `GET /resumes/batch/{batch_id}` - Get batch status
- `POST /resumes/parse-batch/{batch_id}` - Parse resumes
- `GET /candidates/job/{job_id}` - List candidates
- `GET /candidates/{candidate_id}` - Get candidate details
- `GET /ranking/{job_id}` - Get ranking results
- `POST /ranking/run/{job_id}` - Run ranking
- `PUT /ranking/status/{ranking_id}` - Update ranking status
- `GET /ranking/shortlisted/{job_id}` - Get shortlisted
- `GET /export/ranking/{job_id}` - Export ranking
- `GET /export/shortlisted/{job_id}` - Export shortlisted

### Admin Endpoints
- `GET /admin/dashboard` - Admin stats
- `GET /admin/recruiters` - List recruiters
- `PUT /admin/recruiters/{recruiter_id}/toggle-status` - Toggle status
- `GET /admin/jobs` - List all jobs
- `GET /admin/candidates` - List all candidates
- `GET /admin/resume-uploads` - List batches
- `GET /admin/rankings` - List rankings

## Authentication

- JWT tokens stored in `localStorage`
- Automatic Bearer token injection in all API requests
- 401 redirects to login on auth failure
- Role-based route protection (recruiter vs admin)

## Key Features

### Responsive Design
- Desktop sidebar navigation
- Mobile bottom navigation
- Touch-friendly mobile UI
- Adaptive layouts for all screen sizes

### State Management
- React Context for authentication
- Local state for page data
- Loading and error states

### API Integration
- Axios interceptors for JWT handling
- Error handling with user-friendly messages
- File uploads with multipart/form-data

## Troubleshooting

### CORS Issues
Ensure backend is running on `http://127.0.0.1:8000`

### Login Issues
- Clear localStorage and reload
- Check backend is running
- Verify credentials are correct

### API Errors
Check browser console for detailed error messages from backend

## Development Tips

- Use React DevTools for debugging
- Check Network tab for API calls
- Verify JWT token in localStorage
- Use Tailwind Intellisense extension

## License

This project is part of the Smart Talent Selection Engine platform.
