import { useEffect, useRef, useState } from "react"
import { PageHeader } from "../components/common/PageHeader.tsx"
import ResumeUpload from "../components/resumes/ResumeUpload.tsx"
import { ResumeList } from "../components/resumes/ResumeList.tsx"
import { ResumeDetailsModal } from "../components/resumes/ResumeList.tsx"
import { resumeService } from "../services/resumeService.ts"
import type { Resume, ResumeListItem } from "../types"
import ErrorMessage from "../components/common/ErrorMessage.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"

const Resumes: React.FC = () => {
  const [resumes, setResumes] = useState<ResumeListItem[]>([])
  const [initialLoading, setInitialLoading] = useState(true)
  const [error, setError] = useState("")
  const [search, setSearch] = useState("")
  const [statusFilter, setStatusFilter] = useState("")
  const [detailsModalOpen, setDetailsModalOpen] = useState(false)
  const [selectedResume, setSelectedResume] = useState<Resume | null>(null)
  const [deleteId, setDeleteId] = useState("")
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)

  const resumesRef = useRef(resumes)
  resumesRef.current = resumes

  const loadResumes = async (isInitial = false) => {
    if (isInitial) setInitialLoading(true)
    try {
      const data = await resumeService.list()
      setResumes(data)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to load resumes"
      const detail = err && typeof err === "object" && "response" in err
        ? (err as { response?: { data?: { detail?: string } } }).response?.data?.detail
        : undefined
      setError(detail || errorMessage)
    } finally {
      if (isInitial) setInitialLoading(false)
    }
  }

  // Initial load only
  useEffect(() => {
    loadResumes(true)
  }, [])

  // Poll status for processing/pending resumes only (not full list refresh)
  useEffect(() => {
    const interval = setInterval(async () => {
      const processing = resumesRef.current.filter(
        (r) => r.processing_status === "PROCESSING" || r.processing_status === "PENDING"
      )
      if (processing.length === 0) return

      let hasChanges = false
      const updates: Record<string, string> = {}

      for (const r of processing) {
        try {
          const status = await resumeService.getStatus(r.id)
          if (status.processing_status !== r.processing_status) {
            hasChanges = true
            updates[r.id] = status.processing_status
          }
        } catch {
          // Ignore polling errors
        }
      }

      if (hasChanges) {
        setResumes((prev) =>
          prev.map((res) => {
            const newStatus = updates[res.id]
            return newStatus ? { ...res, processing_status: newStatus } : res
          })
        )
      }
    }, 5000)
    return () => clearInterval(interval)
  }, [])

  const filteredResumes = resumes.filter(
    (r) =>
      r.original_filename.toLowerCase().includes(search.toLowerCase()) ||
      (!statusFilter || r.processing_status === statusFilter)
  )

  const handleUploadSuccess = () => {
    setDetailsModalOpen(false)
    setSelectedResume(null)
    loadResumes()
  }

  const handleViewDetails = async (resumeId: string) => {
    try {
      const fullResume = await resumeService.get(resumeId)
      setSelectedResume(fullResume)
      setDetailsModalOpen(true)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to load resume details"
      setError(errorMessage)
    }
  }

  const handleDelete = async () => {
    try {
      await resumeService.delete(deleteId)
      setDeleteId("")
      setDeleteDialogOpen(false)
      await loadResumes()
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to delete resume"
      const detail = err && typeof err === "object" && "response" in err
        ? (err as { response?: { data?: { detail?: string } } }).response?.data?.detail
        : undefined
      setError(detail || errorMessage)
    }
  }

  if (initialLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner />
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        title="Resumes"
        subtitle="Upload and manage candidate resumes"
      />

      <div className="flex items-center gap-4 mb-6">
        <div className="flex-1">
          <input
            type="text"
            placeholder="Search by filename..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">All Statuses</option>
          <option value="PENDING">Pending</option>
          <option value="PROCESSING">Processing</option>
          <option value="COMPLETED">Completed</option>
          <option value="FAILED">Failed</option>
        </select>
      </div>

      {error && <ErrorMessage message={error} />}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ResumeList
            resumes={filteredResumes}
            onViewDetails={handleViewDetails}
            onDelete={(id) => {
              setDeleteId(id)
              setDeleteDialogOpen(true)
            }}
          />
        </div>
        <div className="lg:col-span-1">
          <ResumeUpload onSuccess={handleUploadSuccess} />
        </div>
      </div>

      <ResumeDetailsModal
        isOpen={detailsModalOpen}
        onClose={() => {
          setDetailsModalOpen(false)
          setSelectedResume(null)
        }}
        resume={selectedResume}
      />

      {deleteDialogOpen && (
        <>
          <div
            className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40"
            onClick={() => setDeleteDialogOpen(false)}
          />
          <div className="fixed inset-0 z-50 overflow-y-auto">
            <div className="flex min-h-full items-end justify-center p-4 text-center sm:items-center sm:p-0">
              <div className="relative w-full max-w-md overflow-hidden rounded-xl bg-white p-6 shadow-xl">
                <div className="mb-4">
                  <h3 className="text-lg font-semibold text-slate-900">
                    Delete Resume
                  </h3>
                  <p className="mt-1 text-sm text-slate-600">
                    Are you sure you want to delete this resume? This action cannot be undone.
                  </p>
                </div>
                <div className="mt-4 flex justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => setDeleteDialogOpen(false)}
                    className="px-4 py-2 text-sm font-medium text-slate-600 bg-slate-100 rounded-md hover:bg-slate-200"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    onClick={handleDelete}
                    className="px-4 py-2 text-sm font-medium text-white bg-red-600 rounded-md hover:bg-red-700"
                  >
                    Delete
                  </button>
                </div>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}

export default Resumes
