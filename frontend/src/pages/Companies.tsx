import { useEffect, useState } from "react"
import { companyService } from "../services/companyService.ts"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { Button } from "../components/common/Button.tsx"
import { InputField } from "../components/common/InputField.tsx"
import { Modal } from "../components/common/Modal.tsx"
import { ConfirmationDialog } from "../components/common/ConfirmationDialog.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import type { Company, CompanyCreateInput, CompanyUpdateInput } from "../types"
import { Plus, Edit2, Trash2, Building2, Briefcase, Mail, Phone, MapPin, Globe } from "lucide-react"

const Companies: React.FC = () => {
  const [companies, setCompanies] = useState<Company[]>([])
  const [error, setError] = useState("")
  const [companiesError, setCompaniesError] = useState("")
  const [companiesLoading, setCompaniesLoading] = useState(true)
  const [search, setSearch] = useState("")

  const [createModalOpen, setCreateModalOpen] = useState(false)
  const [editModalOpen, setEditModalOpen] = useState(false)
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)

  const [deleteId, setDeleteId] = useState("")
  const [editForm, setEditForm] = useState<Company | null>(null)

  const [createLoading, setCreateLoading] = useState(false)
  const [updateLoading, setUpdateLoading] = useState(false)

  const [createForm, setCreateForm] = useState<CompanyCreateInput>({
    name: "",
    description: "",
    website: "",
    industry: "",
    email: "",
    phone: "",
    location: "",
  })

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
    loadCompanies()
  }, [])

  const filteredCompanies = companies.filter(
    (c) =>
      c.name.toLowerCase().includes(search.toLowerCase()) ||
      (c.industry && c.industry.toLowerCase().includes(search.toLowerCase())) ||
      (c.location && c.location.toLowerCase().includes(search.toLowerCase()))
  )

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")
    setCreateLoading(true)
    try {
      const input: CompanyCreateInput = {
        name: createForm.name.trim(),
        description: (createForm.description ?? "").trim() || undefined,
        website: (createForm.website ?? "").trim() || undefined,
        industry: (createForm.industry ?? "").trim() || undefined,
        email: (createForm.email ?? "").trim() || undefined,
        phone: (createForm.phone ?? "").trim() || undefined,
        location: (createForm.location ?? "").trim() || undefined,
      }
      await companyService.create(input)
      setCreateModalOpen(false)
      setCreateForm({
        name: "",
        description: "",
        website: "",
        industry: "",
        email: "",
        phone: "",
        location: "",
      })
      await loadCompanies()
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string } } }
      setError(
        apiErr.response?.data?.detail || "Failed to create company"
      )
    } finally {
      setCreateLoading(false)
    }
  }

  const handleEdit = (company: Company) => {
    setEditForm(company)
    setEditModalOpen(true)
  }

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")
    setUpdateLoading(true)
    try {
      if (!editForm) return
      const input: CompanyUpdateInput = {}
      if (editForm.name !== undefined) input.name = editForm.name
      if (editForm.description !== undefined)
        input.description = editForm.description ?? undefined
      if (editForm.website !== undefined)
        input.website = editForm.website ?? undefined
      if (editForm.industry !== undefined)
        input.industry = editForm.industry ?? undefined
      if (editForm.email !== undefined)
        input.email = editForm.email ?? undefined
      if (editForm.phone !== undefined)
        input.phone = editForm.phone ?? undefined
      if (editForm.location !== undefined)
        input.location = editForm.location ?? undefined

      await companyService.update(editForm.id, input)
      setEditModalOpen(false)
      setEditForm(null)
      await loadCompanies()
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string } } }
      setError(
        apiErr.response?.data?.detail || "Failed to update company"
      )
    } finally {
      setUpdateLoading(false)
    }
  }

  const handleDelete = async () => {
    if (!deleteId) return
    setError("")
    try {
      await companyService.delete(deleteId)
      setDeleteDialogOpen(false)
      setDeleteId("")
      await loadCompanies()
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string } } }
      setError(
        apiErr.response?.data?.detail || "Failed to delete company"
      )
    }
  }

  if (companiesLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner />
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        title="Companies"
        subtitle="Manage your organization profiles and associated job postings"
      />

      <div className="flex items-center justify-between mb-6">
        <div className="flex w-full max-w-md">
          <InputField
            label="Search companies"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by name, industry, or location..."
            className="w-full"
          />
        </div>
        <Button
          onClick={() => setCreateModalOpen(true)}
          variant="primary"
        >
          <Plus size={18} /> Create Company
        </Button>
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
          {error}
        </div>
      )}

      {companiesError && (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center mb-6">
          <Building2 size={48} className="mx-auto mb-4 text-slate-400" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">
            Failed to load companies
          </h3>
          <p className="text-sm text-slate-500 mb-4">{companiesError}</p>
          <Button
            variant="outline"
            onClick={loadCompanies}
            disabled={companiesLoading}
          >
            Retry
          </Button>
        </div>
      )}

      {!companiesError && filteredCompanies.length === 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center mb-6">
          <Building2 size={48} className="mx-auto mb-4 text-slate-400" />
          <h3 className="text-lg font-medium text-slate-900 mb-2">
            No companies found
          </h3>
          {search ? (
            <p className="text-sm text-slate-500 mb-6">
              No companies match your search criteria.
            </p>
          ) : (
            <p className="text-sm text-slate-500 mb-6">
              Create your first company to get started. Jobs require a company.
            </p>
          )}
          <Button
            variant="primary"
            onClick={() => setCreateModalOpen(true)}
          >
            <Plus size={18} /> Create Company
          </Button>
        </div>
      )}

      {!companiesError && filteredCompanies.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredCompanies.map((company) => (
            <div
              key={company.id}
              className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden flex flex-col h-full"
            >
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-slate-900">
                      {company.name}
                    </h3>
                    {company.industry && (
                      <p className="text-xs font-medium text-blue-600 uppercase tracking-wider mb-1">
                        {company.industry}
                      </p>
                    )}
                  </div>
                </div>

                {company.description && (
                  <p className="text-sm text-slate-600 mb-4 line-clamp-2">
                    {company.description}
                  </p>
                )}

                <div className="space-y-2 mb-4">
                  {company.location && (
                    <div className="flex items-start gap-2 text-sm text-slate-600">
                      <MapPin size={14} className="shrink-0 mt-0.5" />
                      <span>{company.location}</span>
                    </div>
                  )}
                  {company.website && (
                    <div className="flex items-start gap-2 text-sm text-slate-600">
                      <Globe size={14} className="shrink-0 mt-0.5" />
                      <span className="text-blue-600 hover:underline">
                        {company.website}
                      </span>
                    </div>
                  )}
                  {company.email && (
                    <div className="flex items-center gap-2 text-sm text-slate-600">
                      <Mail size={14} className="shrink-0" />
                      <span>{company.email}</span>
                    </div>
                  )}
                  {company.phone && (
                    <div className="flex items-center gap-2 text-sm text-slate-600">
                      <Phone size={14} className="shrink-0" />
                      <span>{company.phone}</span>
                    </div>
                  )}
                </div>

                <div className="border-t border-slate-100 pt-4">
                  <div className="flex items-center justify-between text-sm mb-2">
                    <span className="font-medium text-slate-900">
                      Total Jobs
                    </span>
                    <span className="font-semibold text-slate-900">
                      {company.total_jobs}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-xs text-slate-500">
                    <span className="flex items-center gap-1">
                      <Briefcase size={12} className="text-green-600" />
                      Active: {company.active_jobs}
                    </span>
                    <span className="flex items-center gap-1 ml-4">
                      <span className="text-yellow-600">D</span>{" "}
                      Draft: {company.draft_jobs}
                    </span>
                  </div>
                </div>
              </div>

              <div className="p-4 border-t border-slate-100 bg-slate-50">
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      // Navigate to company details
                      window.location.href = `/companies/${company.id}`
                    }}
                    className="flex-1"
                  >
                    View Details
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleEdit(company)}
                    className="flex-1"
                  >
                    <Edit2 size={14} />
                  </Button>
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => {
                      setDeleteId(company.id)
                      setDeleteDialogOpen(true)
                    }}
                    className="flex-1"
                  >
                    <Trash2 size={14} />
                  </Button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal
        isOpen={createModalOpen}
        onClose={() => setCreateModalOpen(false)}
        title="Create New Company"
      >
        <form onSubmit={handleCreate} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <InputField
              label="Company Name *"
              value={createForm.name}
              onChange={(e) =>
                setCreateForm({ ...createForm, name: e.target.value })
              }
              required
              error={error.includes("name") ? error : undefined}
            />
            <InputField
              label="Industry"
              value={createForm.industry}
              onChange={(e) =>
                setCreateForm({ ...createForm, industry: e.target.value })
              }
            />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <InputField
              label="Website"
              type="url"
              placeholder="https://example.com"
              value={createForm.website}
              onChange={(e) =>
                setCreateForm({ ...createForm, website: e.target.value })
              }
            />
            <InputField
              label="Email"
              type="email"
              placeholder="hello@company.com"
              value={createForm.email}
              onChange={(e) =>
                setCreateForm({ ...createForm, email: e.target.value })
              }
            />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <InputField
              label="Phone"
              placeholder="+1 (555) 000-0000"
              value={createForm.phone}
              onChange={(e) =>
                setCreateForm({ ...createForm, phone: e.target.value })
              }
            />
            <InputField
              label="Location"
              placeholder="City, Country"
              value={createForm.location}
              onChange={(e) =>
                setCreateForm({ ...createForm, location: e.target.value })
              }
            />
          </div>
          <InputField
            label="Description"
            value={createForm.description}
            onChange={(e) =>
              setCreateForm({ ...createForm, description: e.target.value })
            }
          />
          {error && (
            <div className="text-sm text-red-600 mb-2">{error}</div>
          )}
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="ghost" onClick={() => setCreateModalOpen(false)}>
              Cancel
            </Button>
            <Button variant="primary" isLoading={createLoading}>
              Create Company
            </Button>
          </div>
        </form>
      </Modal>

      <Modal
        isOpen={editModalOpen}
        onClose={() => setEditModalOpen(false)}
        title="Edit Company"
      >
        {editForm && (
          <form onSubmit={handleUpdate} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <InputField
                label="Company Name *"
                value={editForm.name}
                onChange={(e) =>
                  setEditForm({ ...editForm, name: e.target.value })
                }
                required
              />
              <InputField
                label="Industry"
                value={editForm.industry || ""}
                onChange={(e) =>
                  setEditForm({ ...editForm, industry: e.target.value })
                }
              />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <InputField
                label="Website"
                type="url"
                value={editForm.website || ""}
                onChange={(e) =>
                  setEditForm({ ...editForm, website: e.target.value })
                }
              />
              <InputField
                label="Email"
                type="email"
                value={editForm.email || ""}
                onChange={(e) =>
                  setEditForm({ ...editForm, email: e.target.value })
                }
              />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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
            </div>
            <InputField
              label="Description"
              value={editForm.description || ""}
              onChange={(e) =>
                setEditForm({ ...editForm, description: e.target.value })
              }
            />
            {error && (
              <div className="text-sm text-red-600 mb-2">{error}</div>
            )}
            <div className="flex justify-end gap-2 pt-4">
              <Button variant="ghost" onClick={() => setEditModalOpen(false)}>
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
        title="Delete Company"
        message="Are you sure you want to delete this company? This action cannot be undone if the company has no jobs."
        confirmLabel="Delete"
      />
    </div>
  )
}

export default Companies
