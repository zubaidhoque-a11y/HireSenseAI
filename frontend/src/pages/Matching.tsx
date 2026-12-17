import { useEffect, useState } from "react"
import { matchingService } from "../services/matchingService.ts"
import { candidateService } from "../services/candidateService.ts"
import { jobService } from "../services/jobService.ts"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { Button } from "../components/common/Button.tsx"
import { SelectField } from "../components/common/SelectField.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import { EmptyState } from "../components/common/EmptyState.tsx"
import type {
  Candidate,
  Job,
  JobAnalysis,
  MatchRequest,
  MatchResult,
} from "../types"
import { ChevronDown, ChevronUp, BarChart3 } from "lucide-react"

const scoreColor = (score: number) => {
  if (score >= 80) return "text-green-600 bg-green-50"
  if (score >= 60) return "text-yellow-600 bg-yellow-50"
  return "text-red-600 bg-red-50"
}

const scoreBadge = (score: number) => (
  <span
    className={`px-2 py-1 rounded text-xs font-medium ${scoreColor(score)}`}
  >
    {score.toFixed(0)}
  </span>
)

const Matching: React.FC = () => {
  const [jobs, setJobs] = useState<Job[]>([])
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [selectedJobId, setSelectedJobId] = useState<string>("")
  const [matches, setMatches] = useState<MatchResult[]>([])
  const [jobAnalysis, setJobAnalysis] = useState<JobAnalysis | null>(null)
  const [loading, setLoading] = useState(true)
  const [analyzing, setAnalyzing] = useState(false)
  const [matching, setMatching] = useState(false)
  const [error, setError] = useState("")
  const [expandedMatch, setExpandedMatch] = useState<string | null>(null)

  const loadData = async () => {
    try {
      setLoading(true)
      const [jobsData, candidatesData] = await Promise.all([
        jobService.list({ skip: 0, limit: 100 }),
        candidateService.list({ skip: 0, limit: 200 }),
      ])
      setJobs(jobsData)
      setCandidates(candidatesData)
      if (jobsData.length > 0 && !selectedJobId) {
        setSelectedJobId(jobsData[0].id)
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to load data"
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const candidateById = (id: string) =>
    candidates.find((c) => c.id === id)

  const handleAnalyze = async () => {
    if (!selectedJobId) return
    setAnalyzing(true)
    setError("")
    try {
      const analysis = await matchingService.analyzeJob(selectedJobId)
      setJobAnalysis(analysis)
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to analyze job description"
      )
    } finally {
      setAnalyzing(false)
    }
  }

  const handleMatch = async () => {
    if (!selectedJobId) return
    setMatching(true)
    setError("")
    setMatches([])
    try {
      const request: MatchRequest = { limit: 100 }
      const response = await matchingService.matchCandidates(
        selectedJobId,
        request
      )
      setMatches(response.matches)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to match candidates")
    } finally {
      setMatching(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner />
      </div>
    )
  }

  if (jobs.length === 0) {
    return (
      <div>
        <PageHeader title="Candidate Matching" subtitle="Match candidates to jobs" />
        <EmptyState
          title="No jobs found"
          description="Create a job posting first to run candidate matching."
        />
      </div>
    )
  }

  const selectedJob = jobs.find((j) => j.id === selectedJobId)
  const jobMatches = matches.filter((m) => m.job_id === selectedJobId)
  const rankedMatches = [...jobMatches].sort(
    (a, b) => b.overall_score - a.overall_score
  )

  return (
    <div>
      <PageHeader
        title="Candidate Matching"
        subtitle="AI-powered candidate-to-job matching with explainable scores"
      />

      {error && (
        <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
          {error}
        </div>
      )}

      <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6 shadow-sm">
        <div className="flex flex-col md:flex-row gap-4 items-end">
          <div className="flex-1">
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Select Job
            </label>
            <SelectField
              value={selectedJobId}
              onChange={(e) => {
                setSelectedJobId(e.target.value)
                setMatches([])
                setJobAnalysis(null)
              }}
              options={jobs.map((j) => ({ value: j.id, label: j.title }))}
            />
          </div>
          <div className="flex gap-2">
            <Button
              onClick={handleAnalyze}
              disabled={analyzing || !selectedJob}
              isLoading={analyzing}
            >
              {analyzing ? "Analyzing..." : "Analyze JD with AI"}
            </Button>
            <Button
              onClick={handleMatch}
              disabled={matching || !selectedJob}
              isLoading={matching}
              variant="primary"
            >
              {matching ? "Matching..." : "Match Candidates"}
            </Button>
          </div>
        </div>

        {selectedJob && jobAnalysis && (
          <div className="mt-4 p-4 rounded-lg bg-blue-50 border border-blue-100">
            <h4 className="text-sm font-semibold text-blue-900 mb-1">
              JD Analysis
            </h4>
            <p className="text-sm text-blue-800 mb-1">
              Required skills:{" "}
              {jobAnalysis.extracted_required_skills.join(", ") || "None detected"}
            </p>
            <p className="text-sm text-blue-800">
              Experience:{' '}
              {jobAnalysis.extracted_minimum_experience &&
              jobAnalysis.extracted_maximum_experience
                ? `${jobAnalysis.extracted_minimum_experience}-${jobAnalysis.extracted_maximum_experience} years`
                : jobAnalysis.extracted_experience_level ||
                  "Not specified"}
            </p>
          </div>
        )}
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-900">
            Ranked Matches
            <BarChart3 size={16} className="ml-2 text-slate-400" />
          </h3>
          <span className="text-xs font-medium text-slate-500">
            {rankedMatches.length} candidate(s)
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead className="bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600 w-1/4">
                  Candidate
                </th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right w-16">
                  Score
                </th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right w-20">
                  Skills
                </th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right w-24">
                  Experience
                </th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right w-20">
                  Education
                </th>
                <th className="px-6 py-3 text-sm font-semibold text-slate-600 text-right w-20">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {rankedMatches.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center">
                    <EmptyState
                      title="No matches yet"
                      description="Select a job and run matching to see ranked candidates."
                    />
                  </td>
                </tr>
              ) : (
                rankedMatches.map((match) => {
                  const candidate = candidateById(match.candidate_id)
                  const isExpanded = expandedMatch === match.id
                  return (
                    <tr key={match.id} className="hover:bg-slate-50 group">
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center text-slate-600 text-sm font-medium">
                            {candidate?.full_name.charAt(0).toUpperCase() || "?"}
                          </div>
                          <div>
                            <p className="text-sm font-medium text-slate-900">
                              {candidate?.full_name || "Unknown Candidate"}
                            </p>
                            <p className="text-xs text-slate-500">
                              {candidate?.total_experience != null
                                ? `${candidate.total_experience} years exp`
                                : "Experience not specified"}
                            </p>
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-right">
                        {scoreBadge(match.overall_score)}
                      </td>
                      <td className="px-6 py-4 text-right">
                        {scoreBadge(match.skills_score)}
                      </td>
                      <td className="px-6 py-4 text-right">
                        {scoreBadge(match.experience_score)}
                      </td>
                      <td className="px-6 py-4 text-right">
                        {scoreBadge(match.education_score)}
                      </td>
                      <td className="px-6 py-4 text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() =>
                            setExpandedMatch(
                              isExpanded ? null : match.id
                            )
                          }
                        >
                          {isExpanded ? (
                            <ChevronUp size={14} />
                          ) : (
                            <ChevronDown size={14} />
                          )}
                        </Button>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>

        {expandedMatch && rankedMatches.length > 0 && (
          <tr>
            <td colSpan={6} className="px-6 py-4 bg-slate-50">
              <div className="p-4 rounded-lg border border-slate-200">
                {(() => {
                  const match = rankedMatches.find((m) => m.id === expandedMatch)
                  if (!match) return null
                  return (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <h4 className="text-sm font-semibold text-slate-900 mb-2">
                          Match Explanation
                        </h4>
                        <p className="text-sm text-slate-600">
                          {match.explanation || "No explanation available."}
                        </p>
                      </div>
                      <div className="space-y-2">
                        {match.matched_skills.length > 0 && (
                          <div>
                            <p className="text-xs font-semibold text-green-700 mb-1">
                              Matched Skills
                            </p>
                            <div className="flex flex-wrap gap-1">
                              {match.matched_skills.map((s) => (
                                <span
                                  key={s}
                                  className="px-2 py-1 rounded bg-green-100 text-green-700 text-xs border border-green-200"
                                >
                                  {s}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                        {match.missing_skills.length > 0 && (
                          <div>
                            <p className="text-xs font-semibold text-red-700 mb-1">
                              Missing Skills
                            </p>
                            <div className="flex flex-wrap gap-1">
                              {match.missing_skills.map((s) => (
                                <span
                                  key={s}
                                  className="px-2 py-1 rounded bg-red-100 text-red-700 text-xs border border-red-200"
                                >
                                  {s}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  )
                })()}
              </div>
            </td>
          </tr>
        )}
      </div>
    </div>
  )
}

export default Matching
