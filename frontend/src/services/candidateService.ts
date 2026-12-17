import api from "./api.ts"
import type {
  Candidate,
  CandidateCreateInput,
  CandidateUpdateInput,
  PaginationParams,
} from "../types"

export const candidateService = {
  list: async (params: PaginationParams = {}): Promise<Candidate[]> => {
    const response = await api.get<Candidate[]>("/candidates/", { params })
    return response.data
  },

  get: async (id: string): Promise<Candidate> => {
    const response = await api.get<Candidate>(`/candidates/${id}`)
    return response.data
  },

  create: async (input: CandidateCreateInput): Promise<Candidate> => {
    const response = await api.post<Candidate>("/candidates/", input)
    return response.data
  },

  update: async (id: string, input: CandidateUpdateInput): Promise<Candidate> => {
    const response = await api.patch<Candidate>(`/candidates/${id}`, input)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/candidates/${id}`)
  },
}
