import { useEffect, useState } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { companyService } from "../services/companyService.ts"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { Button } from "../components/common/Button.tsx"
import { EmptyState } from "../components/common/EmptyState.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import type { Company, Job } from "../types"
import {
  Building2,
  Briefcase,
  Mail,
  Phone,
  MapPin,
  Globe,
  ChevronLeft,
  Plus,
  Clock,
  CheckCircle2,
} from "lucide-react"

const CompanyDetails: React.FC = () => {
  const { id } = useParams()
  const navigate = useNavigate()

  const [company, setCompany] = useState<Company | null>(null)
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  const loadCompany = async () => {
    if (!id) return
    setLoading(true)
    setError("")
    try {
      const [companyData, jobsData] = await Promise.all([
        companyService.get(id),
        companyService.getJobs(id),
      ])
      setCompany(companyData)
      setJobs(jobsData)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load company"
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCompany()
  }, [id])

  const handlePostJob = () => {
    navigate(`/jobs?company_id=${company?.id}`)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner />
      </div>
    )
  }

  if (error || !company) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-8 text-center">
        <Building2 size={48} className="mx-auto mb-4 text-slate-400" />
        <h3 className="text-lg font-medium text-slate-900 mb-2">
          {error || "Company not found"}
        </h3>
        <Button variant="outline" onClick={() => navigate("/companies")}>
          <ChevronLeft size={16} /> Back to Companies
        </Button>
      </div>
    )
  }

  const activeJobs = jobs.filter((j) => j.status === "ACTIVE")
  const draftJobs = jobs.filter((j) => j.status === "DRAFT")
  const closedJobs = jobs.filter((j) => j.status === "CLOSED")

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <PageHeader
            title={company.name}
            subtitle="Company profile and job postings"
          />
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            onClick={() => navigate("/companies")}
          >
            <ChevronLeft size={16} /> Back
          </Button>
          <Button
            variant="primary"
            onClick={handlePostJob}
          >
            <Plus size={18} /> Post New Job
          </Button>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-6">
        <div className="lg:col-span-3">
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="mb-6">
              <h2 className="text-xl font-bold text-slate-900 mb-2">
                {company.name}
              </h2>
              {company.industry && (
                <p className="text-xs font-medium text-blue-600 uppercase tracking-wider">
                  {company.industry}
                </p>
              )}
            </div>

            <div className="space-y-4">
              {company.description && (
                <div>
                  <h3 className="text-sm font-semibold text-slate-700 mb-1">
                    Description
                  </h3>
                  <p className="text-sm text-slate-600">
                    {company.description}
                  </p>
                </div>
              )}
              {company.location && (
                <div className="flex items-start gap-3">
                  <MapPin size={16} className="shrink-0 text-slate-400 mt-0.5" />
                  <div>
                    <h3 className="text-sm font-semibold text-slate-700 mb-1">
                      Location
                    </h3>
                    <p className="text-sm text-slate-600">
                      {company.location}
                    </p>
                  </div>
                </div>
              )}
              {company.website && (
                <div className="flex items-start gap-3">
                  <Globe size={16} className="shrink-0 text-slate-400 mt-0.5" />
                  <div>
                    <h3 className="text-sm font-semibold text-slate-700 mb-1">
                      Website
                    </h3>
                    <p className="text-sm text-slate-600">
                      <a
                        href={company.website}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-blue-600 hover:underline"
                      >
                        {company.website}
                      </a>
                    </p>
                  </div>
                </div>
              )}
              {company.email && (
                <div className="flex items-center gap-3">
                  <Mail size={16} className="shrink-0 text-slate-400" />
                  <div>
                    <h3 className="text-sm font-semibold text-slate-700 mb-1">
                      Email
                    </h3>
                    <p className="text-sm text-slate-600">
                      {company.email}
                    </p>
                  </div>
                </div>
              )}
              {company.phone && (
                <div className="flex items-center gap-3">
                  <Phone size={16} className="shrink-0 text-slate-400" />
                  <div>
                    <h3 className="text-sm font-semibold text-slate-700 mb-1">
                      Phone
                    </h3>
                    <p className="text-sm text-slate-600">
                      {company.phone}
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="lg:col-span-1">
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-sm font-semibold text-slate-700 mb-4">
              Job Overview
            </h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 rounded-lg bg-blue-50">
                <div>
                  <p className="text-xs text-blue-600 font-medium uppercase">
                    Total Jobs
                  </p>
                  <p className="text-lg font-bold text-slate-900">
                    {company.total_jobs}
                  </p>
                </div>
                <Briefcase size={20} className="text-blue-600" />
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-green-50">
                <div>
                  <p className="text-xs text-green-600 font-medium uppercase">
                    Active
                  </p>
                  <p className="text-lg font-bold text-slate-900">
                    {activeJobs.length}
                  </p>
                </div>
                <CheckCircle2 size={20} className="text-green-600" />
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-yellow-50">
                <div>
                  <p className="text-xs text-yellow-600 font-medium uppercase">
                    Draft
                  </p>
                  <p className="text-lg font-bold text-slate-900">
                    {draftJobs.length}
                  </p>
                </div>
                <Clock size={20} className="text-yellow-600" />
              </div>
              <div className="flex items-center justify-between p-3 rounded-lg bg-red-50">
                <div>
                  <p className="text-xs text-red-600 font-medium uppercase">
                    Closed
                  </p>
                  <p className="text-lg font-bold text-slate-900">
                    {closedJobs.length}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-900">
            Job Postings
          </h3>
          <span className="text-xs font-medium text-slate-500">
            {jobs.length} job(s)
          </span>
        </div>
        <div className="overflow-x-auto">
          {jobs.length === 0 ? (
            <div className="p-8 text-center">
              <EmptyState
                title="No jobs yet"
                description="Post your first job for this company."
                icon={<Briefcase size={32} className="text-slate-400" />}
              />
              <div className="mt-6">
                <Button
                  variant="primary"
                  onClick={handlePostJob}
                >
                  <Plus size={18} /> Post New Job
                </Button>
              </div>
            </div>
          ) : (
            <table className="w-full text-left">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600 w-1/3">
                    Title
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Location
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Employment Type
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Status
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Created
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {jobs.map((job) => (
                  <tr key={job.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4">
                      <p className="text-sm font-medium text-slate-900">
                        {job.title}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-sm text-slate-600">
                        {job.location || "Not specified"}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-sm text-slate-600">
                        {job.employment_type || "Not specified"}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      <span
                        className={`px-2 py-1 rounded text-xs font-medium ${
                          job.status === "ACTIVE"
                            ? "bg-green-100 text-green-700"
                            : job.status === "DRAFT"
                            ? "bg-yellow-100 text-yellow-700"
                            : "bg-red-100 text-red-700"
                        }`}
                      >
                        {job.status}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-sm text-slate-600">
                        {new Date(job.created_at).toLocaleDateString()}
                      </p>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}

export default CompanyDetails
