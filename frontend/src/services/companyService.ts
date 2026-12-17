import api from "./api.ts"
import type {
  Company,
  CompanyCreateInput,
  CompanyUpdateInput,
  Job,
  PaginationParams,
} from "../types"

export const companyService = {
  list: async (params: PaginationParams = {}): Promise<Company[]> => {
    const response = await api.get<Company[]>("/companies/", { params })
    return response.data
  },

  get: async (id: string): Promise<Company> => {
    const response = await api.get<Company>(`/companies/${id}`)
    return response.data
  },

  getJobs: async (
    companyId: string,
    params?: PaginationParams
  ): Promise<Job[]> => {
    const response = await api.get<Job[]>(
      `/companies/${companyId}/jobs`,
      { params }
    )
    return response.data
  },

  create: async (input: CompanyCreateInput): Promise<Company> => {
    const response = await api.post<Company>("/companies/", input)
    return response.data
  },

  update: async (id: string, input: CompanyUpdateInput): Promise<Company> => {
    const response = await api.patch<Company>(`/companies/${id}`, input)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/companies/${id}`)
  },
}
