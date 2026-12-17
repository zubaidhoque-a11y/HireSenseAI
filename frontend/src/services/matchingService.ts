import api from "./api.ts"
import type {
  JobAnalysis,
  MatchRequest,
  MatchResponse,
  MatchResult,
} from "../types"

export const matchingService = {
  analyzeJob: async (jobId: string): Promise<JobAnalysis> => {
    const response = await api.post<JobAnalysis>(`/matching/analyze-job/${jobId}`)
    return response.data
  },

  matchCandidates: async (
    jobId: string,
    request?: MatchRequest
  ): Promise<MatchResponse> => {
    const response = await api.post<MatchResponse>(
      `/matching/match/${jobId}`,
      request
    )
    return response.data
  },

  listMatches: async (
    jobId: string,
    params?: { skip?: number; limit?: number }
  ): Promise<MatchResponse> => {
    const response = await api.get<MatchResponse>(
      `/matching/matches/${jobId}`,
      { params }
    )
    return response.data
  },

  getMatch: async (matchId: string): Promise<MatchResult> => {
    const response = await api.get<MatchResult>(`/matching/match/${matchId}`)
    return response.data
  },
}
