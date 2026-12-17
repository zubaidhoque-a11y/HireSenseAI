import React from "react"
import { FileText, Download, Trash2 } from "lucide-react"
import { Button } from "../../components/common/Button.tsx"
import { StatusBadge } from "../../components/common/StatusBadge.tsx"
import type { ResumeListItem } from "../../types"
import type { Resume } from "../../types"

interface ResumeDetailsModalProps {
  isOpen: boolean
  onClose: () => void
  resume: Resume | null
}

const ResumeDetailsModal: React.FC<ResumeDetailsModalProps> = ({
  isOpen,
  onClose,
  resume,
}) => {
  if (!isOpen || !resume) return null

  return (
    <div className="fixed inset-0 z-50 overflow-hidden">
      <div className="fixed inset-0 bg-black/40 backdrop-blur-sm" onClick={onClose} />
      <div className="fixed inset-0 z-50 overflow-y-auto">
        <div className="flex min-h-full items-end justify-center p-4 text-center sm:items-center sm:p-0">
          <div className="relative w-full max-w-2xl overflow-hidden rounded-xl bg-white p-6 shadow-xl">
            <div className="mb-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-slate-900">
                  Resume Details
                </h3>
                <button
                  type="button"
                  onClick={onClose}
                  className="text-slate-400 hover:text-slate-600"
                >
                  <Trash2 size={20} />
                </button>
              </div>
              <p className="text-sm text-slate-500">
                {resume.original_filename} ({resume.file_type.toUpperCase()})
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="text-sm font-medium text-slate-600 mb-2">
                  Candidate Information
                </h4>
                <div className="space-y-3">
                  <div className="flex justify-between border-b border-slate-100 pb-2">
                    <span className="text-sm text-slate-500">Name</span>
                    <span className="text-sm font-medium text-slate-900">
                      {resume.extracted_full_name || "Not available"}
                    </span>
                  </div>
                  <div className="flex justify-between border-b border-slate-100 pb-2">
                    <span className="text-sm text-slate-500">Email</span>
                    <span className="text-sm font-medium text-slate-900">
                      {resume.extracted_email || "Not available"}
                    </span>
                  </div>
                  <div className="flex justify-between border-b border-slate-100 pb-2">
                    <span className="text-sm text-slate-500">Phone</span>
                    <span className="text-sm font-medium text-slate-900">
                      {resume.extracted_phone || "Not available"}
                    </span>
                  </div>
                  <div className="flex justify-between border-b border-slate-100 pb-2">
                    <span className="text-sm text-slate-500">
                      Years of Experience
                    </span>
                    <span className="text-sm font-medium text-slate-900">
                      {resume.extracted_years_of_experience !== null && resume.extracted_years_of_experience !== undefined
                        ? `${resume.extracted_years_of_experience} years`
                        : "Not available"}
                    </span>
                  </div>
                </div>
              </div>

              <div>
                <h4 className="text-sm font-medium text-slate-600 mb-2">
                  Skills
                </h4>
                {resume.extracted_skills.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {resume.extracted_skills.map((skill) => (
                      <span
                        key={skill}
                        className="px-2 py-0.5 rounded bg-blue-50 text-blue-700 text-xs border border-blue-100"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-slate-500">Not available</p>
                )}

                {resume.extracted_education.length > 0 && (
                  <div className="mt-4">
                    <h4 className="text-sm font-medium text-slate-600 mb-2">
                      Education
                    </h4>
                    <div className="space-y-2">
                      {resume.extracted_education.map((edu, idx) => (
                        <div key={idx} className="text-sm text-slate-600">
                          {JSON.stringify(edu)}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {resume.extracted_experience.length > 0 && (
                  <div className="mt-4">
                    <h4 className="text-sm font-medium text-slate-600 mb-2">
                      Experience
                    </h4>
                    <div className="space-y-2">
                      {resume.extracted_experience.map((exp, idx) => (
                        <div key={idx} className="text-sm text-slate-600">
                          {JSON.stringify(exp)}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="mt-6 pt-6 border-t border-slate-100">
              <h4 className="text-sm font-medium text-slate-600 mb-2">
                Processing Status
              </h4>
              <StatusBadge status={resume.processing_status} />
            </div>

            <div className="mt-6 flex justify-end">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 text-sm font-medium text-slate-600 bg-slate-100 rounded-md hover:bg-slate-200"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

interface ResumeListProps {
  resumes: ResumeListItem[]
  onViewDetails: (resumeId: string) => void
  onDelete: (id: string) => void
}

const ResumeList: React.FC<ResumeListProps> = ({
  resumes,
  onViewDetails,
  onDelete,
}) => {
  if (resumes.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-8 text-center">
        <div className="w-12 h-12 rounded-full bg-slate-100 flex items-center justify-center text-slate-400 mx-auto mb-4">
          <FileText size={24} />
        </div>
        <h3 className="text-lg font-medium text-slate-900">No resumes yet</h3>
        <p className="text-sm text-slate-500 mt-1">
          Upload your first resume to get started.
        </p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead className="bg-slate-50 border-b border-slate-200">
            <tr>
              <th className="px-6 py-3 text-sm font-semibold text-slate-600 w-1/3">
                File Name
              </th>
              <th className="px-6 py-3 text-sm font-semibold text-slate-600 w-1/4">
                Type
              </th>
              <th className="px-6 py-3 text-sm font-semibold text-slate-600">
                Uploaded
              </th>
              <th className="px-6 py-3 text-sm font-semibold text-slate-600 w-1/5">
                Status
              </th>
              <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right w-20">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {resumes.map((resume) => (
              <tr key={resume.id} className="hover:bg-slate-50">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded bg-slate-100 flex items-center justify-center text-slate-600 text-sm font-medium">
                      {resume.original_filename.charAt(0).toUpperCase()}
                    </div>
                    <p className="text-sm font-medium text-slate-900">
                      {resume.original_filename}
                    </p>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <p className="text-sm text-slate-600 capitalize">
                    {resume.file_type}
                  </p>
                </td>
                <td className="px-6 py-4">
                  <p className="text-sm text-slate-600">
                    {new Date(resume.uploaded_at).toLocaleDateString()}
                  </p>
                </td>
                <td className="px-6 py-4">
                  <StatusBadge status={resume.processing_status} />
                </td>
                <td className="px-6 py-4 text-right">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => onViewDetails(resume.id)}
                  >
                    <Download size={14} /> View
                  </Button>
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => onDelete(resume.id)}
                  >
                    <Trash2 size={14} />
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export { ResumeList, ResumeDetailsModal }
export default ResumeList
