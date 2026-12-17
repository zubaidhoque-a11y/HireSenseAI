import api from "./api.ts"
import type {
  Job,
  JobCreateInput,
  JobUpdateInput,
  PaginationParams,
} from "../types"

export const jobService = {
  list: async (
    params: PaginationParams & { status?: string } = {}
  ): Promise<Job[]> => {
    const response = await api.get<Job[]>("/jobs/", { params })
    return response.data
  },

  get: async (id: string): Promise<Job> => {
    const response = await api.get<Job>(`/jobs/${id}`)
    return response.data
  },

  create: async (input: JobCreateInput): Promise<Job> => {
    const response = await api.post<Job>("/jobs/", input)
    return response.data
  },

  update: async (id: string, input: JobUpdateInput): Promise<Job> => {
    const response = await api.patch<Job>(`/jobs/${id}`, input)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/jobs/${id}`)
  },
}
