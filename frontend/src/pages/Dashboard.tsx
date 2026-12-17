import { useEffect, useState } from "react"
import { jobService } from "../services/jobService.ts"
import { candidateService } from "../services/candidateService.ts"
import { applicationService } from "../services/applicationService.ts"
import { companyService } from "../services/companyService.ts"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { StatCard } from "../components/common/StatCard.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import { EmptyState } from "../components/common/EmptyState.tsx"
import { StatusBadge } from "../components/common/StatusBadge.tsx"
import type { Company, Job, Candidate, Application } from "../types"
import { ChevronRight } from "lucide-react"

const Dashboard: React.FC = () => {
  const [jobs, setJobs] = useState<Job[]>([])
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [applications, setApplications] = useState<Application[]>([])
  const [companies, setCompanies] = useState<Company[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  const loadData = async () => {
    try {
      setLoading(true)
      const [jobsData, candidatesData, applicationsData, companiesData] =
        await Promise.all([
          jobService.list({ limit: 5 }),
          candidateService.list({ limit: 5 }),
          applicationService.list({ limit: 5 }),
          companyService.list({ skip: 0, limit: 100 }),
        ])
      setJobs(jobsData)
      setCandidates(candidatesData)
      setApplications(applicationsData)
      setCompanies(companiesData)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load dashboard data"
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner />
      </div>
    )
  }

  const totalJobs = jobs.length
  const totalCandidates = candidates.length
  const totalApplications = applications.length
  const activeJobs = jobs.filter((j) => j.status === "ACTIVE").length
  const draftJobs = jobs.filter((j) => j.status === "DRAFT").length
  const totalCompanies = companies.length

  return (
    <div>
      <PageHeader
        title="Dashboard"
        subtitle="Overview of your recruitment activity"
      />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard title="Total Companies" value={totalCompanies} />
        <StatCard title="Total Jobs" value={totalJobs} />
        <StatCard title="Active Jobs" value={activeJobs} />
        <StatCard title="Draft Jobs" value={draftJobs} />
        <StatCard title="Total Candidates" value={totalCandidates} />
        <StatCard title="Total Applications" value={totalApplications} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-slate-900">Recent Jobs</h2>
            <a
              href="/jobs"
              className="text-sm text-blue-600 hover:text-blue-700 font-medium"
            >
              View all <ChevronRight size={14} />
            </a>
          </div>
          {jobs.length === 0 ? (
            <EmptyState
              title="No jobs yet"
              description="Create your first job posting to get started."
            />
          ) : (
            <div className="space-y-3">
              {jobs.map((job) => (
                <div key={job.id} className="flex items-center gap-3 py-2 border-b border-slate-50 last:border-0">
                  <div className="flex items-center justify-center w-8 h-8 rounded bg-blue-50 text-blue-600 text-sm font-medium">
                    J
                  </div>
                  <div className="flex-1">
                    <p className="text-sm font-medium text-slate-900">
                      {job.title}
                    </p>
                    <p className="text-xs text-slate-500">
                      {job.company_id} • {job.status}
                    </p>
                  </div>
                  <StatusBadge status={job.status} />
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-slate-900">Recent Applications</h2>
            <a
              href="/applications"
              className="text-sm text-blue-600 hover:text-blue-700 font-medium"
            >
              View all <ChevronRight size={14} />
            </a>
          </div>
          {applications.length === 0 ? (
            <EmptyState
              title="No applications yet"
              description="Applications will appear here once candidates apply."
            />
          ) : (
            <div className="space-y-3">
              {applications.map((app) => (
                <div key={app.id} className="flex items-center gap-3 py-2 border-b border-slate-50 last:border-0">
                  <div className="flex items-center justify-center w-8 h-8 rounded bg-slate-100 text-slate-600 text-sm font-medium">
                    A
                  </div>
                  <div className="flex-1">
                    <p className="text-sm font-medium text-slate-900">
                      Application #{app.id.slice(0, 8)}
                    </p>
                    <p className="text-xs text-slate-500">
                      {app.application_status}
                    </p>
                  </div>
                  <StatusBadge status={app.application_status} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {error && (
        <div className="mt-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
          {error}
        </div>
      )}
    </div>
  )
}

export default Dashboard
