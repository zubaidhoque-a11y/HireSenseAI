import api from "./api.ts"
import type {
  Application,
  ApplicationCreateInput,
  ApplicationUpdateInput,
  PaginationParams,
} from "../types"

export const applicationService = {
  list: async (
    params: PaginationParams & { job_id?: string } = {}
  ): Promise<Application[]> => {
    const response = await api.get<Application[]>("/applications/", { params })
    return response.data
  },

  get: async (id: string): Promise<Application> => {
    const response = await api.get<Application>(`/applications/${id}`)
    return response.data
  },

  create: async (input: ApplicationCreateInput): Promise<Application> => {
    const response = await api.post<Application>("/applications/", input)
    return response.data
  },

  update: async (
    id: string,
    input: ApplicationUpdateInput
  ): Promise<Application> => {
    const response = await api.patch<Application>(`/applications/${id}`, input)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/applications/${id}`)
  },
}
