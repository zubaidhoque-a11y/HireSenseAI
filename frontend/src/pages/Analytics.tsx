import { useEffect, useState } from "react"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { StatCard } from "../components/common/StatCard.tsx"
import { EmptyState } from "../components/common/EmptyState.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import { jobService } from "../services/jobService.ts"
import { candidateService } from "../services/candidateService.ts"
import { applicationService } from "../services/applicationService.ts"
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts"
import type { Job, Candidate, Application } from "../types"

const COLORS = ["#4f46e5", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4"]

const Analytics: React.FC = () => {
  const [jobs, setJobs] = useState<Job[]>([])
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [applications, setApplications] = useState<Application[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  const loadData = async () => {
    try {
      setLoading(true)
      const [jobsData, candidatesData, applicationsData] = await Promise.all([
        jobService.list({ skip: 0, limit: 100 }),
        candidateService.list({ skip: 0, limit: 100 }),
        applicationService.list({ skip: 0, limit: 100 }),
      ])
      setJobs(jobsData)
      setCandidates(candidatesData)
      setApplications(applicationsData)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load analytics data"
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

  const statusDistribution: Record<string, number> = {}
  applications.forEach((app) => {
    statusDistribution[app.application_status] =
      (statusDistribution[app.application_status] || 0) + 1
  })

  const statusEntries = Object.entries(statusDistribution)

  return (
    <div>
        <PageHeader
          title="Analytics"
          subtitle="Recruitment metrics and insights"
        />

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <StatCard title="Total Jobs" value={jobs.length} />
          <StatCard title="Total Candidates" value={candidates.length} />
          <StatCard title="Total Applications" value={applications.length} />
          <StatCard
            title="Active Jobs"
            value={jobs.filter((j) => j.status === "ACTIVE").length}
          />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-slate-900 mb-6">
              Applications by Status
            </h3>
            {statusEntries.length === 0 ? (
              <EmptyState
                title="No application data"
                description="Applications will appear in the chart once they are created."
              />
            ) : (
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={statusEntries.map(([name, value]) => ({ name, value }))}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      fill="#8884d8"
                      label
                    >
                      {statusEntries.map((_, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-slate-900 mb-6">
              Jobs by Status
            </h3>
            {jobs.length === 0 ? (
              <EmptyState
                title="No job data"
                description="Jobs will appear in the chart once they are created."
              />
            ) : (
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={jobs}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="title" tick={{ fontSize: 12 }} />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="status" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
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

export default Analytics
