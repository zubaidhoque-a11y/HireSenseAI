import { useEffect, useState } from "react"
import { useSearchParams, useNavigate } from "react-router-dom"
import { jobService } from "../services/jobService.ts"
import { companyService } from "../services/companyService.ts"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { Button } from "../components/common/Button.tsx"
import { InputField } from "../components/common/InputField.tsx"
import { SelectField } from "../components/common/SelectField.tsx"
import { StatusBadge } from "../components/common/StatusBadge.tsx"
import { Modal } from "../components/common/Modal.tsx"
import { ConfirmationDialog } from "../components/common/ConfirmationDialog.tsx"
import { EmptyState } from "../components/common/EmptyState.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import type { Job, JobCreateInput, Company } from "../types"
import { Plus, Edit2, Trash2, Building2 } from "lucide-react"

const Jobs: React.FC = () => {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const [jobs, setJobs] = useState<Job[]>([])
  const [companies, setCompanies] = useState<Company[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [search, setSearch] = useState("")
  const [statusFilter, setStatusFilter] = useState("")

  const [companiesLoading, setCompaniesLoading] = useState(false)
  const [companiesError, setCompaniesError] = useState("")

  const [createModalOpen, setCreateModalOpen] = useState(false)
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deleteId, setDeleteId] = useState("")

  const [createLoading, setCreateLoading] = useState(false)
  const [createSuccess, setCreateSuccess] = useState(false)

  const [createForm, setCreateForm] = useState<JobCreateInput>({
    company_id: searchParams.get("company_id") || "",
    title: "",
    description: "",
    status: "DRAFT",
  })

  const loadJobs = async () => {
    try {
      setLoading(true)
      setError("")
      const jobsData = await jobService.list({
        skip: 0,
        limit: 100,
        status: statusFilter || undefined,
      })
      setJobs(jobsData)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load jobs"
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  const loadCompanies = async () => {
    setCompaniesLoading(true)
    setCompaniesError("")
    try {
      const data = await companyService.list({ skip: 0, limit: 100 })
      setCompanies(data)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load companies"
      setCompaniesError(message)
    } finally {
      setCompaniesLoading(false)
    }
  }

  useEffect(() => {
    loadJobs()
    loadCompanies()
  }, [statusFilter])

  const filteredJobs = jobs.filter(
    (job) =>
      job.title.toLowerCase().includes(search.toLowerCase()) ||
      (job.location && job.location.toLowerCase().includes(search.toLowerCase()))
  )

  const validateCreateForm = (): string | null => {
    if (!createForm.company_id) return "Please select a company."
    if (!createForm.title.trim()) return "Job title is required."
    if (!createForm.description.trim()) return "Job description is required."
    if (
      createForm.minimum_experience !== undefined &&
      createForm.minimum_experience !== null &&
      createForm.maximum_experience !== undefined &&
      createForm.maximum_experience !== null &&
      createForm.minimum_experience > createForm.maximum_experience
    ) {
      return "Minimum experience cannot exceed maximum experience."
    }
    return null
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")
    setCreateSuccess(false)

    const validationError = validateCreateForm()
    if (validationError) {
      setError(validationError)
      return
    }

    setCreateLoading(true)
    try {
      const input: JobCreateInput = {
        company_id: createForm.company_id,
        title: createForm.title.trim(),
        description: createForm.description.trim(),
        location: createForm.location || undefined,
        employment_type: createForm.employment_type || undefined,
        experience_level: createForm.experience_level || undefined,
        required_skills: createForm.required_skills,
        preferred_skills: createForm.preferred_skills,
        minimum_experience: createForm.minimum_experience,
        maximum_experience: createForm.maximum_experience,
        status: createForm.status,
      }
      await jobService.create(input)
      setCreateSuccess(true)
      setCreateModalOpen(false)
      setCreateForm({
        company_id: "",
        title: "",
        description: "",
        status: "DRAFT",
      })
      await loadJobs()
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string } } }
      setError(
        apiErr.response?.data?.detail || "Failed to create job"
      )
    } finally {
      setCreateLoading(false)
    }
  }

  const handleEdit = (job: Job) => {
    setEditModalOpenHelper(true)
    setEditForm(job)
  }

  const handleUpdate = async (e: React.FormEvent, jobId: string) => {
    e.preventDefault()
    setError("")
    setUpdateLoading(true)
    try {
      if (!editForm) return
      const updateData: Record<string, unknown> = {}
      if (editForm.title !== undefined) updateData.title = editForm.title.trim()
      if (editForm.description !== undefined)
        updateData.description = editForm.description.trim()
      if (editForm.location !== undefined) updateData.location = editForm.location
      if (editForm.employment_type !== undefined)
        updateData.employment_type = editForm.employment_type
      if (editForm.experience_level !== undefined)
        updateData.experience_level = editForm.experience_level
      if (editForm.required_skills !== undefined)
        updateData.required_skills = editForm.required_skills
      if (editForm.preferred_skills !== undefined)
        updateData.preferred_skills = editForm.preferred_skills
      if (editForm.minimum_experience !== undefined)
        updateData.minimum_experience = editForm.minimum_experience
      if (editForm.maximum_experience !== undefined)
        updateData.maximum_experience = editForm.maximum_experience
      if (editForm.status !== undefined) updateData.status = editForm.status

      await jobService.update(jobId, updateData)
      setEditModalOpenHelper(false)
      await loadJobs()
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string } } }
      setError(
        apiErr.response?.data?.detail || "Failed to update job"
      )
    } finally {
      setUpdateLoading(false)
    }
  }

  const handleDelete = async () => {
    try {
      await jobService.delete(deleteId)
      setDeleteDialogOpen(false)
      setDeleteId("")
      await loadJobs()
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to delete job"
      setError(message)
    } finally {
      setDeleteDialogOpen(false)
    }
  }

  const [editModalOpen, setEditModalOpenHelper] = useState(false)
  const [updateLoading, setUpdateLoading] = useState(false)
  const [editForm, setEditForm] = useState<Job | null>(null)

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner />
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        title="Jobs"
        subtitle="Manage your job postings"
      />

      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <Button
            onClick={() => setCreateModalOpen(true)}
            variant="primary"
            disabled={companies.length === 0}
          >
            <Plus size={18} /> Create Job
          </Button>
          {companies.length === 0 && (
            <Button
              variant="outline"
              onClick={() => navigate("/companies")}
            >
              <Building2 size={18} /> Create Company First
            </Button>
          )}
        </div>
        <div className="flex-1">
          <InputField
            label="Search jobs"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by title or location..."
          />
        </div>
        <SelectField
          label="Status"
          options={[
            { value: "", label: "All Status" },
            { value: "DRAFT", label: "Draft" },
            { value: "ACTIVE", label: "Active" },
            { value: "CLOSED", label: "Closed" },
          ]}
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        />
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
          {error}
        </div>
      )}

      {companiesError && companies.length === 0 && (
        <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm flex items-center gap-2">
          {companiesError}
          <Button
            variant="ghost"
            size="sm"
            onClick={loadCompanies}
            disabled={companiesLoading}
          >
            Retry
          </Button>
        </div>
      )}

      {companies.length === 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center mb-6">
          <Building2 size={48} className="mx-auto mb-4 text-slate-400" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">
            No companies found
          </h3>
          <p className="text-sm text-slate-500 mb-6">
            You need to create a company before posting a job.
          </p>
          <div className="flex justify-center gap-3">
            <Button
              variant="primary"
              onClick={() => navigate("/companies")}
            >
              <Plus size={18} /> Create Company
            </Button>
            <Button
              variant="outline"
              onClick={() => setCreateModalOpen(true)}
            >
              Create Job
            </Button>
          </div>
          <p className="mt-4 text-xs text-slate-400">
            Create a company first, then post jobs under it.
          </p>
        </div>
      )}

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                  Title
                </th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                  Company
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
                <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredJobs.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center">
                    <EmptyState
                      title="No jobs found"
                      description="Try adjusting your search or filter criteria."
                    />
                  </td>
                </tr>
              ) : (
                filteredJobs.map((job) => (
                  <tr key={job.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4">
                      <p className="text-sm font-medium text-slate-900">
                        {job.title}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-sm text-slate-600">{job.company_id}</p>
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
                      <StatusBadge status={job.status} />
                    </td>
                    <td className="px-6 py-4">
                      <p className="text-sm text-slate-600">
                        {new Date(job.created_at).toLocaleDateString()}
                      </p>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleEdit(job)}
                      >
                        <Edit2 size={16} />
                      </Button>
                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => {
                          setDeleteId(job.id)
                          setDeleteDialogOpen(true)
                        }}
                      >
                        <Trash2 size={16} />
                      </Button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      <Modal
        isOpen={createModalOpen}
        onClose={() => setCreateModalOpen(false)}
        title="Create New Job"
      >
        <form onSubmit={handleCreate} className="space-y-4" noValidate>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <SelectField
              label="Company"
              options={[
                { value: "", label: "Select a company" },
                ...companies.map((c) => ({ value: c.id, label: c.name })),
              ]}
              value={createForm.company_id}
              onChange={(e) =>
                setCreateForm({ ...createForm, company_id: e.target.value })
              }
              required
              error={error.includes("company") ? error : undefined}
            />
            <InputField
              label="Job Title"
              value={createForm.title}
              onChange={(e) =>
                setCreateForm({ ...createForm, title: e.target.value })
              }
              required
              error={error.includes("title") ? error : undefined}
            />
          </div>
          <InputField
            label="Description"
            value={createForm.description}
            onChange={(e) =>
              setCreateForm({ ...createForm, description: e.target.value })
            }
            required
            error={error.includes("description") ? error : undefined}
          />
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <InputField
              label="Location"
              value={createForm.location || ""}
              onChange={(e) =>
                setCreateForm({ ...createForm, location: e.target.value })
              }
            />
            <InputField
              label="Employment Type"
              value={createForm.employment_type || ""}
              onChange={(e) =>
                setCreateForm({ ...createForm, employment_type: e.target.value })
              }
            />
            <InputField
              label="Experience Level"
              value={createForm.experience_level || ""}
              onChange={(e) =>
                setCreateForm({ ...createForm, experience_level: e.target.value })
              }
            />
            <InputField
              label="Min Experience (years)"
              type="number"
              value={String(createForm.minimum_experience || "")}
              onChange={(e) =>
                setCreateForm({
                  ...createForm,
                  minimum_experience: e.target.value
                    ? parseInt(e.target.value)
                    : undefined,
                })
              }
            />
            <InputField
              label="Max Experience (years)"
              type="number"
              value={String(createForm.maximum_experience || "")}
              onChange={(e) =>
                setCreateForm({
                  ...createForm,
                  maximum_experience: e.target.value
                    ? parseInt(e.target.value)
                    : undefined,
                })
              }
            />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="mb-4">
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Required Skills
              </label>
              <input
                type="text"
                placeholder="e.g. Python, React, SQL"
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                onChange={(e) =>
                  setCreateForm({
                    ...createForm,
                    required_skills: e.target.value
                      ? e.target.value.split(",").map((s) => s.trim())
                      : [],
                  })
                }
              />
            </div>
            <div className="mb-4">
              <label className="block text-sm font-medium text-slate-700 mb-1">
                Preferred Skills
              </label>
              <input
                type="text"
                placeholder="e.g. AWS, Docker, Kubernetes"
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                onChange={(e) =>
                  setCreateForm({
                    ...createForm,
                    preferred_skills: e.target.value
                      ? e.target.value.split(",").map((s) => s.trim())
                      : [],
                  })
                }
              />
            </div>
          </div>
          <SelectField
            label="Status"
            options={[
              { value: "DRAFT", label: "Draft" },
              { value: "ACTIVE", label: "Active" },
              { value: "CLOSED", label: "Closed" },
            ]}
            value={createForm.status}
            onChange={(e) =>
              setCreateForm({ ...createForm, status: e.target.value })
            }
          />
          {createSuccess && (
            <div className="mb-4 p-3 rounded-md bg-green-50 border border-green-200 text-green-800 text-sm">
              Job created successfully.
            </div>
          )}
          {error && (
            <div className="text-sm text-red-600 mb-2">{error}</div>
          )}
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="ghost" onClick={() => setCreateModalOpen(false)}>
              Cancel
            </Button>
            <Button variant="primary" isLoading={createLoading} disabled={createLoading}>
              Create Job
            </Button>
          </div>
        </form>
      </Modal>

      <Modal
        isOpen={editModalOpen}
        onClose={() => setEditModalOpenHelper(false)}
        title="Edit Job"
      >
        {editForm && (
          <form onSubmit={(e) => handleUpdate(e, editForm.id)} className="space-y-4">
            <InputField
              label="Job Title"
              value={editForm.title}
              onChange={(e) =>
                setEditForm({ ...editForm, title: e.target.value })
              }
              required
            />
            <InputField
              label="Description"
              value={editForm.description}
              onChange={(e) =>
                setEditForm({ ...editForm, description: e.target.value })
              }
              required
            />
            <InputField
              label="Location"
              value={editForm.location || ""}
              onChange={(e) =>
                setEditForm({ ...editForm, location: e.target.value })
              }
            />
            <InputField
              label="Employment Type"
              value={editForm.employment_type || ""}
              onChange={(e) =>
                setEditForm({ ...editForm, employment_type: e.target.value })
              }
            />
            <SelectField
              label="Status"
              options={[
                { value: "DRAFT", label: "Draft" },
                { value: "ACTIVE", label: "Active" },
                { value: "CLOSED", label: "Closed" },
              ]}
              value={editForm.status}
              onChange={(e) =>
                setEditForm({ ...editForm, status: e.target.value })
              }
            />
            <div className="flex justify-end gap-2 pt-4">
              <Button variant="ghost" onClick={() => setEditModalOpenHelper(false)}>
                Cancel
              </Button>
              <Button variant="primary" isLoading={updateLoading}>
                Save Changes
              </Button>
            </div>
          </form>
        )}
      </Modal>

      <ConfirmationDialog
        isOpen={deleteDialogOpen}
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialogOpen(false)}
        title="Delete Job"
        message="Are you sure you want to delete this job? This action cannot be undone."
        confirmLabel="Delete"
      />
    </div>
  )
}

export default Jobs
