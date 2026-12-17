import { useState, useRef } from "react"
import { Upload, Trash2, FileText } from "lucide-react"
import { Button } from "../../components/common/Button.tsx"
import { resumeService } from "../../services/resumeService.ts"

interface ResumeUploadProps {
  onSuccess?: () => void
}

const MAX_FILE_SIZE = 10 * 1024 * 1024 // 10 MB
const ALLOWED_TYPES = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]

const ResumeUpload: React.FC<ResumeUploadProps> = ({ onSuccess }) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState("")
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(true)
  }

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const files = e.dataTransfer.files
    if (files.length > 0) {
      handleFileSelect(files[0])
    }
  }

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      handleFileSelect(files[0])
    }
  }

  const handleFileSelect = (file: File) => {
    setError("")
    // Validate file type
    if (!ALLOWED_TYPES.includes(file.type)) {
      setError("Only PDF and DOCX files are supported.")
      return
    }
    // Validate file size
    if (file.size > MAX_FILE_SIZE) {
      setError("File size exceeds 10 MB limit.")
      return
    }
    setSelectedFile(file)
  }

  const removeFile = () => {
    setSelectedFile(null)
    setError("")
  }

  const handleUpload = async () => {
    if (!selectedFile) return
    setUploading(true)
    setError("")
    try {
      await resumeService.upload({ file: selectedFile })
      onSuccess?.()
      setSelectedFile(null)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to upload resume"
      const detail = err && typeof err === "object" && "response" in err
        ? (err as { response?: { data?: { detail?: string } } }).response?.data?.detail
        : undefined
      setError(detail || errorMessage)
    } finally {
      setUploading(false)
    }
  }

  if (!selectedFile) {
    return (
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors ${
          dragOver
            ? "bg-blue-50 border-blue-200"
            : "bg-white border-slate-200 hover:border-slate-300"
        }`}
      >
        <div className="flex flex-col items-center justify-center gap-3">
          <div className="w-12 h-12 rounded-full bg-blue-100 flex items-center justify-center text-blue-600">
            <Upload size={24} />
          </div>
          <p className="text-sm font-medium text-slate-900">
            Drag and drop your resume here
          </p>
          <p className="text-xs text-slate-500">
            or click to browse files
          </p>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx"
            className="hidden"
            onChange={handleFileInputChange}
          />
          <Button variant="outline" size="sm" onClick={() => fileInputRef.current?.click()}>
            Browse files
          </Button>
          <p className="text-xs text-slate-400">
            PDF or DOCX • Max 10 MB
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-8 h-8 rounded bg-blue-100 flex items-center justify-center text-blue-600">
          <FileText size={16} />
        </div>
        <h3 className="text-sm font-semibold text-slate-900">Selected File</h3>
      </div>

      <div className="flex items-center gap-4 mb-4">
        <div className="w-10 h-10 rounded bg-slate-100 flex items-center justify-center text-slate-600">
        {selectedFile.type === "application/pdf" ? (
          <FileText size={16} />
        ) : (
          <Upload size={16} />
        )}
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-slate-900 truncate" title={selectedFile.name}>
            {selectedFile.name}
          </p>
          <p className="text-xs text-slate-500">
            {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
          </p>
        </div>
        <Button
          variant="danger"
          size="sm"
          onClick={removeFile}
        >
          <Trash2 size={14} /> Remove
        </Button>
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
          {error}
        </div>
      )}

      <Button
        variant="primary"
        isLoading={uploading}
        onClick={handleUpload}
        disabled={uploading}
      >
        {uploading ? "Uploading..." : "Upload Resume"}
      </Button>
    </div>
  )
}

export default ResumeUpload
