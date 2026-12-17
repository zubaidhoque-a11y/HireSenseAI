import { useEffect, useState } from "react"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { Button } from "../components/common/Button.tsx"
import { InputField } from "../components/common/InputField.tsx"
import { Modal } from "../components/common/Modal.tsx"
import { ConfirmationDialog } from "../components/common/ConfirmationDialog.tsx"
import { EmptyState } from "../components/common/EmptyState.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import { candidateService } from "../services/candidateService.ts"
import type { Candidate, CandidateCreateInput, CandidateUpdateInput } from "../types"
import { Plus, Edit2, Trash2 } from "lucide-react"

const Candidates: React.FC = () => {
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [search, setSearch] = useState("")

  const [createModalOpen, setCreateModalOpen] = useState(false)
  const [editModalOpen, setEditModalOpen] = useState(false)
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [deleteId, setDeleteId] = useState("")

  const [createLoading, setCreateLoading] = useState(false)
  const [editLoading, setEditLoading] = useState(false)

  const [createForm, setCreateForm] = useState<CandidateCreateInput>({
    full_name: "",
    email: "",
    skills: [],
  })

  const [editForm, setEditForm] = useState<Candidate | null>(null)

  const loadCandidates = async () => {
    try {
      setLoading(true)
      const data = await candidateService.list({ skip: 0, limit: 100 })
      setCandidates(data)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load candidates"
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCandidates()
  }, [])

  const filteredCandidates = candidates.filter(
    (c) =>
      c.full_name.toLowerCase().includes(search.toLowerCase()) ||
      c.email.toLowerCase().includes(search.toLowerCase()) ||
      c.skills.some((s) => s.toLowerCase().includes(search.toLowerCase()))
  )

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreateLoading(true)
    try {
      await candidateService.create(createForm)
      setCreateModalOpen(false)
      setCreateForm({ full_name: "", email: "", skills: [] })
      await loadCandidates()
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to create candidate"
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
      const updateData: CandidateUpdateInput = {
        full_name: editForm.full_name,
        email: editForm.email,
        phone: editForm.phone || undefined,
        location: editForm.location || undefined,
        total_experience: editForm.total_experience ?? undefined,
        education: editForm.education,
        skills: editForm.skills,
      }
      await candidateService.update(id, updateData)
      setEditModalOpen(false)
      await loadCandidates()
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to update candidate"
      setError(message)
    } finally {
      setEditLoading(false)
    }
  }

  const handleDelete = async () => {
    try {
      await candidateService.delete(deleteId)
      setDeleteDialogOpen(false)
      setDeleteId("")
      await loadCandidates()
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to delete candidate"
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
          title="Candidates"
          subtitle="Manage your candidate pool"
        />

        <div className="flex items-center gap-4 mb-6">
          <Button
            onClick={() => setCreateModalOpen(true)}
            variant="primary"
          >
            <Plus size={18} /> Add Candidate
          </Button>
          <div className="flex-1">
            <InputField
              label="Search candidates"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by name, email, or skills..."
            />
          </div>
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
                    Name
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Email
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Phone
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Location
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Experience
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                    Skills
                  </th>
                  <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredCandidates.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="px-6 py-12 text-center">
                      <EmptyState
                        title="No candidates found"
                        description="Add your first candidate to get started."
                      />
                    </td>
                  </tr>
                ) : (
                  filteredCandidates.map((candidate) => (
                    <tr key={candidate.id} className="hover:bg-slate-50">
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded bg-slate-100 flex items-center justify-center text-slate-600 text-sm font-medium">
                            {candidate.full_name.charAt(0).toUpperCase()}
                          </div>
                          <p className="text-sm font-medium text-slate-900">
                            {candidate.full_name}
                          </p>
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-slate-600">{candidate.email}</p>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-slate-600">
                          {candidate.phone || "Not provided"}
                        </p>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-slate-600">
                          {candidate.location || "Not specified"}
                        </p>
                      </td>
                      <td className="px-6 py-4">
                        <p className="text-sm text-slate-600">
                          {candidate.total_experience !== null && candidate.total_experience !== undefined
                            ? `${candidate.total_experience} years`
                            : "Not specified"}
                        </p>
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex flex-wrap gap-1">
                          {candidate.skills.slice(0, 3).map((skill) => (
                            <span key={skill} className="px-2 py-0.5 rounded bg-blue-50 text-blue-700 text-xs border border-blue-100">
                              {skill}
                            </span>
                          ))}
                          {candidate.skills.length > 3 && (
                            <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-600 text-xs border border-slate-200">
                              +{candidate.skills.length - 3}
                            </span>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4 text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => {
                            setEditForm(candidate)
                            setEditModalOpen(true)
                          }}
                        >
                          <Edit2 size={16} />
                        </Button>
                        <Button
                          variant="danger"
                          size="sm"
                          onClick={() => {
                            setDeleteId(candidate.id)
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
          title="Add Candidate"
        >
          <form onSubmit={handleCreate} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <InputField
                label="Full Name"
                value={createForm.full_name}
                onChange={(e) =>
                  setCreateForm({ ...createForm, full_name: e.target.value })
                }
                required
              />
              <InputField
                label="Email"
                type="email"
                value={createForm.email}
                onChange={(e) =>
                  setCreateForm({ ...createForm, email: e.target.value })
                }
                required
              />
              <InputField
                label="Phone"
                value={createForm.phone || ""}
                onChange={(e) =>
                  setCreateForm({ ...createForm, phone: e.target.value })
                }
              />
              <InputField
                label="Location"
                value={createForm.location || ""}
                onChange={(e) =>
                  setCreateForm({ ...createForm, location: e.target.value })
                }
              />
              <InputField
                label="Total Experience (years)"
                type="number"
                value={String(createForm.total_experience || "")}
                onChange={(e) =>
                  setCreateForm({
                    ...createForm,
                    total_experience: e.target.value
                      ? parseInt(e.target.value)
                      : undefined,
                  })
                }
              />
              <div className="mb-4">
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  Skills
                </label>
                <input
                  type="text"
                  placeholder="e.g. Python, React, SQL"
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  onChange={(e) =>
                    setCreateForm({
                      ...createForm,
                      skills: e.target.value
                        ? e.target.value.split(",").map((s) => s.trim())
                        : [],
                    })
                  }
                />
              </div>
            </div>
            <div className="flex justify-end gap-2 pt-4">
              <Button variant="ghost" onClick={() => setCreateModalOpen(false)}>
                Cancel
              </Button>
              <Button variant="primary" isLoading={createLoading}>
                Add Candidate
              </Button>
            </div>
          </form>
        </Modal>

        <Modal
          isOpen={editModalOpen}
          onClose={() => setEditModalOpen(false)}
          title="Edit Candidate"
        >
          {editForm && (
            <form onSubmit={handleEdit} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <InputField
                  label="Full Name"
                  value={editForm.full_name}
                  onChange={(e) =>
                    setEditForm({ ...editForm, full_name: e.target.value })
                  }
                />
                <InputField
                  label="Email"
                  type="email"
                  value={editForm.email}
                  onChange={(e) =>
                    setEditForm({ ...editForm, email: e.target.value })
                  }
                />
                <InputField
                  label="Phone"
                  value={editForm.phone || ""}
                  onChange={(e) =>
                    setEditForm({ ...editForm, phone: e.target.value })
                  }
                />
                <InputField
                  label="Location"
                  value={editForm.location || ""}
                  onChange={(e) =>
                    setEditForm({ ...editForm, location: e.target.value })
                  }
                />
                <InputField
                  label="Total Experience (years)"
                  type="number"
                  value={String(editForm.total_experience || "")}
                  onChange={(e) =>
                    setEditForm({
                      ...editForm,
                      total_experience: e.target.value
                        ? parseInt(e.target.value)
                        : undefined,
                    })
                  }
                />
                <div className="mb-4">
                  <label className="block text-sm font-medium text-slate-700 mb-1">
                    Skills
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. Python, React, SQL"
                    defaultValue={(editForm.skills || []).join(", ")}
                    className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    onChange={(e) =>
                      setEditForm({
                        ...editForm,
                        skills: e.target.value
                          ? e.target.value.split(",").map((s) => s.trim())
                          : [],
                      })
                    }
                  />
                </div>
              </div>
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
          title="Delete Candidate"
          message="Are you sure you want to delete this candidate? This action cannot be undone."
          confirmLabel="Delete"
        />
      </div>
  )
}

export default Candidates
