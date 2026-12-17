import api from "./api.ts"
import type {
  Resume,
  ResumeListItem,
  ResumeUploadResponse,
  ResumeStatusResponse,
  ResumeUploadInput,
  PaginationParams,
} from "../types"

export const resumeService = {
  upload: async (
    input: ResumeUploadInput
  ): Promise<ResumeUploadResponse> => {
    const formData = new FormData()
    formData.append("file", input.file)
    if (input.candidate_id) {
      formData.append("candidate_id", input.candidate_id)
    }

    const response = await api.post<ResumeUploadResponse>(
      "/resumes/upload",
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    )
    return response.data
  },

  list: async (
    params: PaginationParams = {}
  ): Promise<ResumeListItem[]> => {
    const response = await api.get<ResumeListItem[]>("/resumes/", { params })
    return response.data
  },

  get: async (id: string): Promise<Resume> => {
    const response = await api.get<Resume>(`/resumes/${id}`)
    return response.data
  },

  getStatus: async (id: string): Promise<ResumeStatusResponse> => {
    const response = await api.get<ResumeStatusResponse>(
      `/resumes/${id}/status`
    )
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/resumes/${id}`)
  },
}
