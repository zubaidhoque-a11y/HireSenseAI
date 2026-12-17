import { useEffect, useState } from "react"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { Button } from "../components/common/Button.tsx"
import { SelectField } from "../components/common/SelectField.tsx"
import { StatusBadge } from "../components/common/StatusBadge.tsx"
import { Modal } from "../components/common/Modal.tsx"
import { ConfirmationDialog } from "../components/common/ConfirmationDialog.tsx"
import { EmptyState } from "../components/common/EmptyState.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import { applicationService } from "../services/applicationService.ts"
import { jobService } from "../services/jobService.ts"
import { candidateService } from "../services/candidateService.ts"
import type {
  Application,
  ApplicationCreateInput,
  ApplicationUpdateInput,
  Job,
  Candidate,
} from "../types"
import { Plus, Edit2, Trash2 } from "lucide-react"

const Applications: React.FC = () => {
  const [applications, setApplications] = useState<Application[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [jobFilter, setJobFilter] = useState("")

  const [createModalOpen, setCreateModalOpen] = useState(false)
  const [editModalOpen, setEditModalOpen] = useState(false)
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deleteId, setDeleteId] = useState("")

  const [createLoading, setCreateLoading] = useState(false)
  const [editLoading, setEditLoading] = useState(false)

  const [createForm, setCreateForm] = useState<ApplicationCreateInput>({
    job_id: "",
    candidate_id: "",
    application_status: "PENDING",
  })

  const [editForm, setEditForm] = useState<Application | null>(null)

  const loadData = async () => {
    try {
      setLoading(true)
      const [appsData, jobsData, candidatesData] = await Promise.all([
        applicationService.list({ skip: 0, limit: 100 }),
        jobService.list({ skip: 0, limit: 100 }),
        candidateService.list({ skip: 0, limit: 100 }),
      ])
      setApplications(appsData)
      setJobs(jobsData)
      setCandidates(candidatesData)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load applications"
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [jobFilter])

  const filteredApplications = applications.filter(
    (app) => !jobFilter || app.job_id === jobFilter
  )

  const getJobTitle = (jobId: string) => {
    const job = jobs.find((j) => j.id === jobId)
    return job ? job.title : "Unknown Job"
  }

  const getCandidateName = (candidateId: string) => {
    const candidate = candidates.find((c) => c.id === candidateId)
    return candidate ? candidate.full_name : "Unknown Candidate"
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreateLoading(true)
    try {
      await applicationService.create(createForm)
      setCreateModalOpen(false)
      setCreateForm({ job_id: "", candidate_id: "", application_status: "PENDING" })
      await loadData()
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to create application"
      setError(message)
    } finally {
      setCreateLoading(false)
    }
  }

  const handleEdit = async (e: React.FormEvent) => {
    e.preventDefault()
    setEditLoading(true)
    try {
      if (!editForm) return
      const id = editForm.id
      const updateData: ApplicationUpdateInput = {
        application_status: editForm.application_status,
      }
      await applicationService.update(id, updateData)
      setEditModalOpen(false)
      await loadData()
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to update application"
      setError(message)
    } finally {
      setEditLoading(false)
    }
  }

  const handleDelete = async () => {
    try {
      await applicationService.delete(deleteId)
      setDeleteDialogOpen(false)
      setDeleteId("")
      await loadData()
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to delete application"
      setError(message)
    } finally {
      setDeleteDialogOpen(false)
    }
  }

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
          title="Applications"
          subtitle="Manage job applications"
        />

        <div className="flex items-center gap-4 mb-6">
          <Button
            onClick={() => setCreateModalOpen(true)}
            variant="primary"
          >
            <Plus size={18} /> Add Application
          </Button>
          <SelectField
            label="Filter by Job"
            options={[
              { value: "", label: "All Jobs" },
              ...jobs.map((j) => ({ value: j.id, label: j.title })),
            ]}
            value={jobFilter}
            onChange={(e) => setJobFilter(e.target.value)}
          />
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
            {error}
          </div>
        )}

        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Candidate
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Job
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Status
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Applied
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredApplications.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-6 py-12 text-center">
                      <EmptyState
                        title="No applications found"
                        description="Applications will appear here once candidates apply."
                      />
                    </td>
                  </tr>
                ) : (
                  filteredApplications.map((app) => (
                    <tr key={app.id} className="hover:bg-slate-50">
                      <td className="px-6 py-4">
                        <p className="text-sm font-medium text-slate-900">
                          {getCandidateName(app.candidate_id)}
                        </p>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-slate-600">
                          {getJobTitle(app.job_id)}
                        </p>
                      </td>
                      <td className="px-6 py-4">
                        <StatusBadge status={app.application_status} />
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-slate-600">
                          {new Date(app.created_at).toLocaleDateString()}
                        </p>
                      </td>
                      <td className="px-6 py-4 text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => {
                            setEditForm(app)
                            setEditModalOpen(true)
                          }}
                        >
                          <Edit2 size={16} />
                        </Button>
                        <Button
                          variant="danger"
                          size="sm"
                          onClick={() => {
                            setDeleteId(app.id)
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
          title="Add Application"
        >
          <form onSubmit={handleCreate} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <SelectField
                label="Job"
                options={jobs.map((j) => ({ value: j.id, label: j.title }))}
                value={createForm.job_id}
                onChange={(e) =>
                  setCreateForm({ ...createForm, job_id: e.target.value })
                }
                required
              />
              <SelectField
                label="Candidate"
                options={candidates.map((c) => ({ value: c.id, label: c.full_name }))}
                value={createForm.candidate_id}
                onChange={(e) =>
                  setCreateForm({ ...createForm, candidate_id: e.target.value })
                }
                required
              />
              <SelectField
                label="Status"
                options={[
                  { value: "PENDING", label: "Pending" },
                  { value: "REVIEWED", label: "Reviewed" },
                  { value: "SHORTLISTED", label: "Shortlisted" },
                  { value: "REJECTED", label: "Rejected" },
                  { value: "HIRED", label: "Hired" },
                ]}
                value={createForm.application_status}
                onChange={(e) =>
                  setCreateForm({ ...createForm, application_status: e.target.value })
                }
              />
            </div>
            <div className="flex justify-end gap-2 pt-4">
              <Button variant="ghost" onClick={() => setCreateModalOpen(false)}>
                Cancel
              </Button>
              <Button variant="primary" isLoading={createLoading}>
                Add Application
              </Button>
            </div>
          </form>
        </Modal>

        <Modal
          isOpen={editModalOpen}
          onClose={() => setEditModalOpen(false)}
          title="Update Application Status"
        >
          {editForm && (
            <form onSubmit={handleEdit} className="space-y-4">
              <p className="text-sm text-slate-600 mb-4">
                Application for{" "}
                <strong>{getCandidateName(editForm.candidate_id)}</strong> on job{" "}
                <strong>{getJobTitle(editForm.job_id)}</strong>
              </p>
              <SelectField
                label="Status"
                options={[
                  { value: "PENDING", label: "Pending" },
                  { value: "REVIEWED", label: "Reviewed" },
                  { value: "SHORTLISTED", label: "Shortlisted" },
                  { value: "REJECTED", label: "Rejected" },
                  { value: "HIRED", label: "Hired" },
                ]}
                value={editForm.application_status}
                onChange={(e) =>
                  setEditForm({ ...editForm, application_status: e.target.value })
                }
              />
              <div className="flex justify-end gap-2 pt-4">
                <Button variant="ghost" onClick={() => setEditModalOpen(false)}>
                  Cancel
                </Button>
                <Button variant="primary" isLoading={editLoading}>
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
          title="Delete Application"
          message="Are you sure you want to delete this application? This action cannot be undone."
          confirmLabel="Delete"
        />
      </div>
  )
}

export default Applications
